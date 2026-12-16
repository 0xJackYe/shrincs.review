//! Public catalog reads, including cacheable resource misses. Mirrors api/src/http-catalog.ts. Part 9.
use crate::app::{Lane, Route, cached};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/tasks", Lane::Read, tasks),
    cached("/api/v1/tasks/:id", Lane::Read, task),
    cached("/api/v1/queue", Lane::Read, queue),
    cached("/api/v1/protocol/:version", Lane::Read, protocol),
    cached("/api/v1/status", Lane::Read, status),
    cached("/api/v1/designations", Lane::Read, designations),
    cached("/api/v1/designations/:id", Lane::Read, designation),
];

crate::stubs! {
    handler tasks "readTaskCatalog";
    handler task "readTaskCatalog (one)";
    handler queue "readQueue";
    handler protocol "protocolInfo";
    handler status "statusObject";
    handler designations "allDesignations";
    handler designation "allDesignations (one)";
}
