// /results.txt: the guide the home page's read line points at, for an agent that reads the review's results with its
// operator (lib/agent-context.ts, resultsTxt). Built from the site's own addresses, so a staging build points at itself.
import type { APIRoute } from "astro";
import { resultsTxt } from "../lib/agent-context.ts";
import { textResponse } from "../lib/protocol-response.ts";

export const GET: APIRoute = () => textResponse(resultsTxt());
