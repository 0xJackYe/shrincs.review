# modules/network

Builds the two project VPCs. There is no peering between them or with the default VPC (where the admin box lives), and **no NAT gateway** anywhere.

- **Main VPC `10.42.0.0/16`**:
  - two public `/24`s (`10.42.0.0/24` hosts the egress proxy; `10.42.1.0/24` is spare), routed to the IGW. CloudFront VPC origins also require the VPC to have an IGW;
  - private API `/24` (`10.42.2.0/24`) for the API host (owner decision: no public IP);
  - private orchestrator `/24` (`10.42.10.0/24`);
  - private merge-train `/24` (`10.42.11.0/24`) for the merge-train host (ADR 5098); it exists whether or not the host does;
  - public bake `/24` (`10.42.20.0/24`), used only while an AMI bake runs.
  The private route tables have only `local` plus the **S3 and DynamoDB gateway endpoints**. Their policies allow only the project buckets and the `shrincs-review-*` tables. Everything else goes through the egress proxy.
- **Runner VPC `shrincs-runners` `10.43.0.0/16`**: two private `/20` subnets, no IGW, no NAT, no peering. The only routes are `local` and the S3 gateway endpoint, whose policy allows only the staging and results buckets.
- **Route 53 Resolver DNS Firewall** on the runner VPC: allows only `<bucket>.s3.<region>.amazonaws.com` for the runner buckets, blocks every other name with NXDOMAIN, fails closed.
- The default SGs in both VPCs are emptied.

Implements: 03 §2.1 principles 3 and 5, §2.3 B (Network & DNS Firewall), §3.1 (placement), §3.3. Requirements: REQ-1307, G16, R5. Threats: T-16, T-17, A-04.

The subnet offsets and AZs (`us-east-1a`/`b`) are design choices; the spec gives only sizes. The host-level nftables DNS rate-limiting (03 §2.3 B) is part of the runner AMI.
