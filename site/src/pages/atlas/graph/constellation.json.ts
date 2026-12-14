import type { APIRoute } from "astro";
import { fullConstellation } from "../../../lib/atlas.ts";

export const GET: APIRoute = () =>
  new Response(JSON.stringify(fullConstellation), {
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
