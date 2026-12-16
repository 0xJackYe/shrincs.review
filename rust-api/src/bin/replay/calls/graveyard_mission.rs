//! Direct calls of api/src/graveyard-mission.ts.
use super::{Call, map};
use shrincs_api::graveyard_mission;

pub const CALLS: &[Call] = &[("graveyard-mission.promotedMisalignmentDesignations", |ctx, _| Ok(map(graveyard_mission::promoted_misalignment_designations(ctx)?)))];
