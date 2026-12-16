//! Direct calls of the functions that were in attestations.ts.
use super::Call;
use serde_json::{Value, json};
use shrincs_api::{attestations as a, util::Object};

pub const CALLS: &[Call] = &[
    ("attestations.recordExecutionAttestation", |ctx, args| a::record_execution_attestation(ctx, &args.get::<Object>(0)?, &args.get::<String>(1)?)),
    ("attestations.replayExecutionAttestation", |ctx, args| Ok(a::replay_execution_attestation(ctx, &args.get(0)?)?.into())),
    ("attestations.attestationsForObject", |ctx, args| {
        let hashes: Option<Vec<String>> = args.get(1)?;
        let refs: Option<Vec<&str>> = hashes.as_ref().map(|v| v.iter().map(String::as_str).collect());
        Ok(json!(a::attestations_for_object(ctx, &args.get::<String>(0)?, refs.as_deref())?))
    }),
    ("attestations.hasLivePassingAttestation", |ctx, args| {
        Ok(a::has_live_passing_attestation(ctx, &args.get::<String>(0)?, &args.get::<String>(1)?, args.get::<Option<String>>(2)?.as_deref())?.into())
    }),
    ("attestations.allExecutionAttestations", |ctx, _| Ok(Value::Array(a::all_execution_attestations(ctx)?))),
];
