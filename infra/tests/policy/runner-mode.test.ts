// Runner fleet mode (CONTRACT §1, ADR 5094), the per-VM key layout (CONTRACT §0) and the runner DNS Firewall CNAME
// fix, as static checks over the HCL. Isolation properties of 03 §2.3 B / §3.3 must not move.
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { INFRA, read, resources, stripComments } from "./hcl.ts";

const code = (p: string): string => stripComments(read(join(INFRA, p)));
const RF = "modules/runner-fleet/main.tf";
const ROOT = "envs/prod/main.tf";
const block = (path: string, type: string, name: string): string => {
  const b = resources(code(path), type).find((r) => r.name === name);
  if (!b) throw new Error(`missing ${type}.${name} in ${path}`);
  return b.body;
};
const variable = (path: string, name: string): string => {
  const m = new RegExp(`variable\\s+"${name}"\\s*\\{[\\s\\S]*?\\n\\}`).exec(code(path));
  if (!m) throw new Error(`missing variable ${name} in ${path}`);
  return m[0];
};
const moduleBody = (name: string): string => {
  const m = new RegExp(`module\\s+"${name}"\\s*\\{[\\s\\S]*?\\n\\}`).exec(code(ROOT));
  if (!m) throw new Error(`missing module ${name}`);
  return m[0];
};

describe("fleet mode wiring", () => {
  it("root runner_fleet_mode defaults to quarantine and only accepts quarantine | live", () => {
    const v = variable("envs/prod/variables.tf", "runner_fleet_mode");
    expect(v).toMatch(/default\s*=\s*"quarantine"/);
    expect(v).toMatch(/contains\(\["quarantine", "live"\], var\.runner_fleet_mode\)/);
  });
  it("the module validates mode too and defaults to quarantine", () => {
    const v = variable("modules/runner-fleet/variables.tf", "mode");
    expect(v).toMatch(/default\s*=\s*"quarantine"/);
    expect(v).toMatch(/contains\(\["quarantine", "live"\], var\.mode\)/);
  });
  it("root passes the mode to runner-fleet", () => {
    expect(moduleBody("runner_fleet")).toMatch(/\n\s+mode\s+= var\.runner_fleet_mode\n/);
  });
  it("webhook-ingest gets the jobs queue (URL and SendMessage grant) only in live", () => {
    expect(code(ROOT)).toMatch(/runner_fleet_live = var\.enable_runner_fleet && var\.runner_fleet_mode == "live"/);
    const gab = moduleBody("github_app_broker");
    expect(gab).toMatch(/jobs_queue_arn\s+= local\.runner_fleet_live \? one\(module\.runner_fleet\[\*\]\.jobs_queue_arn\) : null/);
    expect(gab).toMatch(/jobs_queue_url\s+= local\.runner_fleet_live \? one\(module\.runner_fleet\[\*\]\.jobs_queue_url\) : null/);
    // The module turns null into JOB_QUEUE_URL = "disabled" and leaves the queue out of the SendMessage grant.
    const g = code("modules/github-app-broker/main.tf");
    expect(g).toMatch(/JOB_QUEUE_URL\s+= var\.jobs_queue_url == null \? "disabled" : var\.jobs_queue_url/);
    expect(g).toMatch(/queue_arns = \[for a in \[var\.jobs_queue_arn, var\.orchestrator_events_queue_arn, var\.train_events_queue_arn\] : a if a != null && a != ""\]/);
  });
  it("broker-dispatcher and broker-collector exist only when the fleet is enabled and live", () => {
    expect(moduleBody("github_app_broker")).toMatch(/\n\s+enable_runner_fleet\s+= local\.runner_fleet_live\b/);
    const g = code("modules/github-app-broker/main.tf");
    expect(g).toMatch(/dispatcher\s+= \{ enabled = var\.enable_runner_fleet,/);
    expect(g).toMatch(/collector\s+= \{ enabled = var\.enable_runner_fleet,/);
    // The dispatcher keeps its deterministic broker name either way.
    expect(moduleBody("runner_fleet")).toMatch(/broker_dispatcher_function_name = local\.brokers\["dispatcher"\]/);
  });
  it("dispatcher env carries DISPATCH_MODE = var.mode; dispatcher and collector carry RUNNER_ROLE_ID", () => {
    const rf = code(RF);
    expect(rf).toMatch(/DISPATCH_MODE\s+= var\.mode/);
    expect([...rf.matchAll(/RUNNER_ROLE_ID\s+= aws_iam_role\.runner_io\.unique_id/g)]).toHaveLength(2);
  });
  it("dispatcher TEST_PERSON_IDS comes from test_person_ids in quarantine only; root var runner_test_person_ids", () => {
    expect(code(RF)).toMatch(/TEST_PERSON_IDS\s+= local\.quarantine \? join\(",", \[for i in var\.test_person_ids : tostring\(i\)\]\) : ""/);
    for (const [path, name] of [["modules/runner-fleet/variables.tf", "test_person_ids"], ["envs/prod/variables.tf", "runner_test_person_ids"]] as const) {
      const v = variable(path, name);
      expect(v).toMatch(/type\s+= list\(number\)/);
      expect(v).toMatch(/default\s+= \[\]/);
    }
    expect(moduleBody("runner_fleet")).toMatch(/\n\s+test_person_ids\s+= var\.runner_test_person_ids\n/);
  });
  it("launch-template user data carries mode and the runner role id", () => {
    const lt = block(RF, "aws_launch_template", "job");
    expect(lt).toMatch(/\n\s+mode\s+= var\.mode/);
    expect(lt).toMatch(/\n\s+runner_role_id\s+= aws_iam_role\.runner_io\.unique_id/);
  });
});

describe("quarantine-only grants and resources", () => {
  it("the dispatcher may read test-fixtures/* only in quarantine, and has no other s3:GetObject", () => {
    const p = block(RF, "aws_iam_role_policy", "dispatcher");
    const m = /local\.quarantine \? \[\{([\s\S]*?)\}\] : \[\]/.exec(p);
    expect(m, "quarantine-only statement").not.toBeNull();
    expect(m![1]).toMatch(/Action\s+= "s3:GetObject"/);
    expect(m![1]).toMatch(/Resource = "\$\{aws_s3_bucket\.staging\.arn\}\/test-fixtures\/\*"/);
    const rest = p.replace(m![0], "");
    expect(rest).not.toMatch(/s3:GetObject|test-fixtures/);
  });
  it("the FIS template and its role exist only in quarantine", () => {
    const rf = code(RF);
    const fis = [
      ...resources(rf, "aws_fis_experiment_template"),
      ...resources(rf, "aws_iam_role").filter((b) => b.name.startsWith("fis")),
      ...resources(rf, "aws_iam_role_policy").filter((b) => b.name.startsWith("fis")),
    ];
    expect(fis.map((b) => `${b.type}.${b.name}`).sort()).toEqual(["aws_fis_experiment_template.spot_requeue", "aws_iam_role.fis_spot_test", "aws_iam_role_policy.fis_spot_test"]);
    for (const b of fis) expect(b.body, b.name).toMatch(/^\s*count\s+= local\.quarantine \? 1 : 0/);
    expect(rf).toMatch(/quarantine\s+= var\.mode == "quarantine"/);
    for (const f of ["modules/network/main.tf", "modules/github-app-broker/main.tf", ROOT]) expect(code(f)).not.toMatch(/aws_fis_/);
  });
  it("the FIS template interrupts only Spot instances tagged for the spot-requeue test, no stop condition", () => {
    const t = block(RF, "aws_fis_experiment_template", "spot_requeue");
    expect(t).toMatch(/action_id = "aws:ec2:send-spot-instance-interruptions"/);
    expect(t).toMatch(/key\s+= "durationBeforeInterruption"\s*\n\s*value = "PT2M"/);
    expect(t).toMatch(/resource_type\s+= "aws:ec2:spot-instance"/);
    expect(t).toMatch(/selection_mode = "ALL"/);
    expect(t).toMatch(/key\s+= "shrincs:test-scenario"\s*\n\s*value = "spot-requeue"/);
    expect(t).toMatch(/key\s+= "shrincs:test"\s*\n\s*value = "true"/);
    expect(t).toMatch(/stop_condition \{\s*source = "none"\s*\}/);
    expect(t).not.toMatch(/resource_arns/);
  });
  it("the FIS role is assumable by FIS only and may interrupt only instances with both test tags", () => {
    expect(code(RF)).toMatch(/data "aws_iam_policy_document" "fis_assume"[\s\S]*?identifiers = \["fis\.amazonaws\.com"\][\s\S]*?aws:SourceAccount/);
    const p = block(RF, "aws_iam_role_policy", "fis_spot_test");
    expect([...p.matchAll(/Action\s+= "([^"]+)"/g)].map((m) => m[1]).sort()).toEqual(["ec2:DescribeInstances", "ec2:SendSpotInstanceInterruptions"]);
    const send = /Sid\s+= "InterruptTestSpotOnly"[\s\S]*?\} \}/.exec(p)?.[0] ?? "";
    expect(send).toMatch(/"ec2:ResourceTag\/shrincs:test"\s+= "true"/);
    expect(send).toMatch(/"ec2:ResourceTag\/shrincs:test-scenario" = "spot-requeue"/);
    expect(send).toMatch(/instance\/\*/);
  });
  it("outputs the template id (null in live)", () => {
    expect(code("modules/runner-fleet/outputs.tf")).toMatch(/output "fis_spot_requeue_template_id"[\s\S]*?one\(aws_fis_experiment_template\.spot_requeue\[\*\]\.id\)/);
    expect(code("envs/prod/outputs.tf")).toMatch(/one\(module\.runner_fleet\[\*\]\.fis_spot_requeue_template_id\)/);
  });
});

describe("runner isolation unchanged by the mode work (03 §2.3 B, §3.3)", () => {
  it("the runner SG still has exactly its three egress rules (S3 prefix list 443, resolver 53 udp/tcp) and no ingress", () => {
    const rf = code(RF);
    expect(resources(rf, "aws_security_group").map((b) => b.name)).toEqual(["runner"]);
    expect(rf).not.toMatch(/aws_vpc_security_group_ingress_rule|aws_security_group_rule/);
    const eg = resources(rf, "aws_vpc_security_group_egress_rule");
    expect(eg.map((b) => b.name).sort()).toEqual(["runner_dns_tcp", "runner_dns_udp", "runner_s3"]);
    expect(block(RF, "aws_vpc_security_group_egress_rule", "runner_s3")).toMatch(/prefix_list_id\s+= data\.aws_ec2_managed_prefix_list\.s3\.id/);
    for (const n of ["runner_dns_tcp", "runner_dns_udp"]) expect(block(RF, "aws_vpc_security_group_egress_rule", n)).toMatch(/from_port\s+= 53\s*\n\s*to_port\s+= 53\s*\n\s*cidr_ipv4\s+= var\.runner_vpc_resolver_cidr/);
  });
  it("shrincs-runner-io: per-VM keys via ${aws:userid}, never the undocumented ${ec2:InstanceId}", () => {
    const p = block(RF, "aws_iam_role_policy", "runner_io");
    expect(p).toContain('"${aws_s3_bucket.staging.arn}/jobs/$${aws:userid}/*"');
    expect(p).toContain('"${aws_s3_bucket.results.arn}/results/$${aws:userid}/result.tar.zst"');
    expect(p).not.toContain("ec2:InstanceId");
    expect(p).not.toMatch(/test-fixtures/);
    expect([...p.matchAll(/"aws:SourceVpce" = var\.runner_s3_endpoint_id/g)]).toHaveLength(2);
  });
});

describe("runner DNS Firewall follows the S3 CNAME chain only for allowed names", () => {
  const net = "modules/network/main.tf";
  it("the ALLOW rule trusts the redirection chain; the block-all rule does not", () => {
    expect(block(net, "aws_route53_resolver_firewall_rule", "allow_buckets")).toMatch(/firewall_domain_redirection_action = "TRUST_REDIRECTION_DOMAIN"/);
    expect(block(net, "aws_route53_resolver_firewall_rule", "block_everything_else")).not.toMatch(/firewall_domain_redirection_action/);
  });
  it("the queried name must still match exactly (no wildcard in the allow list)", () => {
    expect(block(net, "aws_route53_resolver_firewall_domain_list", "runner_allow")).toMatch(/domains = local\.runner_allowed_fqdns/);
    expect(code(net)).toMatch(/runner_allowed_fqdns = \[for b in var\.runner_bucket_names : "\$\{b\}\.s3\.\$\{var\.region\}\.amazonaws\.com\."\]/);
  });
});
