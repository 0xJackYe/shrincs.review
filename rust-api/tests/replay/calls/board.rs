//! Direct calls of the functions that were in board.ts.
use super::Call;
use shrincs_api::board;

pub const CALLS: &[Call] = &[("board.publicBoard", |ctx, _| board::public_board(ctx))];
