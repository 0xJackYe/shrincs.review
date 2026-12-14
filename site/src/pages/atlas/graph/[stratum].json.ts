import type { APIRoute, GetStaticPaths } from "astro";
import { STRATA, buildStratumGraphShard, type Stratum } from "../../../lib/atlas.ts";

export const getStaticPaths = (() =>
  STRATA.map((stratum) => ({
    params: { stratum },
    props: { stratum },
  }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props }) => {
  const { stratum } = props as { stratum: Stratum };
  const payload = buildStratumGraphShard(stratum);
  return new Response(JSON.stringify(payload), {
    headers: { "content-type": "application/json; charset=utf-8" },
  });
};
