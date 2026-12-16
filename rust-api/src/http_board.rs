//! The public board. Mirrors api/src/http-board.ts and api/src/board.ts. Part 9.
use crate::app::{Lane, Route, cached};

pub const ROUTES: &[Route] = &[cached("/api/v1/board", Lane::Read, board)];

crate::stubs! {
    handler board "readPublicBoard";
}
