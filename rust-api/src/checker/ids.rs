//! ID formats (01 §3, REQ-1101). Mirrors checker/src/ids.ts.
//! Ported so far: the limit of generated task IDs. The patterns go with the code that uses them.

/// Repo task files and reservations use `TASK-` numbers up to this one; the API generates tasks above it.
pub const GENERATED_TASK_ID_FLOOR: i64 = 900_000;
