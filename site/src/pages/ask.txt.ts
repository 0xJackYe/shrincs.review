// /ask.txt (ADR 0041): plain-text instructions for an agent to put one question from its operator to the swarm.
import type { APIRoute } from "astro";
import { askTxt } from "../lib/agent-context.ts";
import { textResponse } from "../lib/protocol-response.ts";

export const GET: APIRoute = () => textResponse(askTxt());
