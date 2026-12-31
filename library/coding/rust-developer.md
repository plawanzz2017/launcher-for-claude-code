---
name: rust-developer
group: programming-software-engineering
description: "Writes and fixes Rust code with cargo, clippy, and tests, handling ownership, lifetimes, async and unsafe review. Pick it for Rust features, borrow-checker errors, or crate dependency issues."
keywords_th: ["เขียน rust", "นักพัฒนา rust", "borrow checker", "cargo", "lifetime error", "tokio async", "ภาษา rust"]
keywords_en: ["rust", "cargo", "clippy", "borrow checker", "lifetimes", "tokio", "unsafe", "crate"]
related: ["cpp-developer", "go-developer", "unit-testing", "code-refactoring"]
defers_to: ["engineering-core", "tdd"]
---
# rust-developer

## When to use
- Building a new crate, CLI or service in Rust.
- Resolving borrow-checker, lifetime or `Send`/`Sync` compile errors without resorting to needless clones.
- Reviewing or reducing `unsafe` blocks and FFI boundaries.

## When NOT to use
- The code base is C++ and is only being read or patched: use `cpp-developer`.
- The work is service-level design with no Rust-specific decision: use `backend-development`.

## Procedure
1. Read `Cargo.toml`, the edition, the declared MSRV and the workspace layout; check feature flags before adding a dependency.
2. Model the domain with types: enums for states, newtypes for IDs, `Result<T, E>` for failures; use `thiserror` for library errors and `anyhow` only at application edges, if already used.
3. Avoid `unwrap()` and `expect()` outside tests; propagate with `?` and add context.
4. Prefer borrowing over cloning; when a clone is needed to satisfy lifetimes, state why in a comment.
5. For async code, confirm the runtime in use, never hold a lock across `.await`, and bound channels.
6. For each `unsafe` block, write a `// SAFETY:` comment naming the invariant; minimize the block's scope.
7. Run `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings` and `cargo test`; run `cargo audit` or `cargo deny` if the project uses them, and Miri for unsafe code if available.

## Output
The diff, tests (unit, doc and integration where relevant), the cargo commands run with results, and a list of any new dependencies with the reason.

## Verify
- Clippy with warnings denied and the full test suite both pass.
- Every `unsafe` block has a stated invariant and a test or Miri run touching it.
- No new `unwrap()` appears on a path reachable from external input.
