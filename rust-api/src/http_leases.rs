//! Public lease reads. Mirrors api/src/http-leases.ts. Part 9.
use crate::app::{Lane, Route, cached};

/// `?include_grace=1` is a signed call: the cache wrapper passes it straight to the handler, which spends
/// `unauth_call(.., "internal")` and checks the signature.
pub const ROUTES: &[Route] = &[cached("/api/v1/leases", Lane::Read, list), cached("/api/v1/leases/:id", Lane::Read, detail)];

crate::stubs! {
    handler list "readLeases";
    handler detail "readLeases (one)";
}
