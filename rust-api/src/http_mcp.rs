//! The MCP endpoint (ADRs 0029, 0041). Its routes are in api/src/app.ts. Part 10.
use crate::app::{Lane, Route, plain};

/// The handler calls `app::public_read` itself. Stateless server: no stream (GET) and no sessions to delete (DELETE).
pub const ROUTES: &[Route] = &[
    plain("POST", "/api/v1/mcp", Lane::Write, mcp),
    plain("GET", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("DELETE", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("PUT", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("PATCH", "/api/v1/mcp", Lane::Read, mcp_method_error),
];

crate::stubs! {
    handler mcp "handleMcpEffect";
    handler mcp_method_error "mcpMethodError";
}
