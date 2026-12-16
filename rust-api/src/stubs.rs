//! Placeholders for handlers that are not ported. Each answers 501 and counts as failing in the replay. To port one,
//! delete its line and write a function of the same name in that file.

/// `handler name "what"` for a `Handler`, `command name "what"` for a `Command`; `what` is the TypeScript function.
#[macro_export]
macro_rules! stubs {
    ($($kind:ident $name:ident $what:literal;)*) => { $($crate::stubs!(@ $kind $name $what);)* };
    (@ handler $name:ident $what:literal) => {
        fn $name(_: &$crate::context::Ctx, _: &$crate::http_boundary::TaskRequest) -> $crate::util::Res<$crate::http_boundary::Reply> {
            $crate::util::not_ported($what)
        }
    };
    (@ command $name:ident $what:literal) => {
        fn $name(
            _: &$crate::context::Ctx, _: &$crate::auth::Auth, _: &$crate::util::Object, _: &$crate::http_boundary::TaskRequest,
        ) -> $crate::util::Res<serde_json::Value> {
            $crate::util::not_ported($what)
        }
    };
}
