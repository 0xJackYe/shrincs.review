//! The Task API in Rust: an experiment. Start with PORTING.md.
//!
//! One module per TypeScript file of `api/src`, with the same names; `checker` holds the parts of `checker/src` the API uses.

#[macro_use]
pub mod stubs;

pub mod api_workers;
pub mod app;
pub mod audit;
pub mod auth;
pub mod autoreview;
pub mod board;
pub mod bugreport;
pub mod checker;
pub mod contentsync;
pub mod context;
pub mod controls;
pub mod db;
pub mod dedup;
pub mod github;
pub mod graveyard_mission;
pub mod guardrail;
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
pub mod http_issue_map;
pub mod http_lease_writes;
pub mod http_leases;
pub mod http_mcp;
pub mod http_public;
pub mod http_session_writes;
pub mod implementers;
pub mod internal;
pub mod issue_map;
pub mod issuefiler;
pub mod js;
pub mod leases;
pub mod linked_accounts;
pub mod lint;
pub mod live_status;
pub mod mcp;
pub mod migrations;
pub mod mutation_boundary;
pub mod onboarding;
pub mod ops;
pub mod ops_community;
pub mod people;
pub mod pr_reconcile;
pub mod questions;
pub mod ratelimit;
pub mod release;
pub mod replenish;
pub mod settle;
pub mod snapshot;
pub mod task_catalog;
pub mod tasks;
pub mod throughput;
pub mod util;
pub mod window;
