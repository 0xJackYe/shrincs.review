//! The Task API in Rust: an experiment. Start with PORTING.md.
//!
//! One module per TypeScript file of `api/src`, with the same names; `checker` holds the parts of `checker/src` the API uses.

#[macro_use]
pub mod stubs;

pub mod app;
pub mod audit;
pub mod auth;
pub mod checker;
pub mod context;
pub mod controls;
pub mod db;
pub mod dedup;
pub mod github;
pub mod graveyard_mission;
pub mod http_accounts;
pub mod http_admin_writes;
pub mod http_board;
pub mod http_boundary;
pub mod http_catalog;
pub mod http_community;
pub mod http_community_writes;
pub mod http_graveyard_mission;
pub mod http_history;
pub mod http_internal;
pub mod http_lease_writes;
pub mod http_leases;
pub mod http_public;
pub mod http_session_writes;
pub mod implementers;
pub mod js;
pub mod leases;
pub mod linked_accounts;
pub mod migrations;
pub mod mutation_boundary;
pub mod onboarding;
pub mod ops;
pub mod people;
pub mod ratelimit;
pub mod replenish;
pub mod tasks;
pub mod throughput;
pub mod util;
pub mod window;
