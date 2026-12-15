import type { APIRoute, GetStaticPaths } from "astro";
import { graphFiles } from "../../../lib/graph-data.ts";
import { isPrimaryShard } from "../../../lib/route-partition.ts";

// The Graph page's files: the layout and codes (graph.bin.gz), the words (graph-text.json.gz), both gzip, unpacked by
// public/js/graph.js; and the still picture (swarm.png) shown with scripts off. The layout is worked out once per
// build, so only the first build worker writes them (lib/route-partition.ts).
const FILES = {
  "graph.bin.gz": { part: "bin", type: "application/octet-stream" },
  "graph-text.json.gz": { part: "text", type: "application/octet-stream" },
  "swarm.png": { part: "png", type: "image/png" },
} as const;
type FileName = keyof typeof FILES;

export const getStaticPaths = (() =>
  isPrimaryShard() ? (Object.keys(FILES) as FileName[]).map((file) => ({ params: { file }, props: { file } })) : []) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props }) => {
  const { file } = props as { file: FileName };
  const f = FILES[file];
  const bytes = graphFiles()[f.part];
  return new Response(new Uint8Array(bytes), { headers: { "content-type": f.type } });
};
