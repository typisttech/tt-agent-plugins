# Packages and APIs

## Visibility and extraction

Start flat. A single binary can use root main.go. Use `cmd/<name>` for several binaries or alongside an importable root. Respect existing layouts. Wire services in main. Use the narrowest internal directory. Its parent's tree bounds imports.

Split by independent state and locks, distinct imports, costly test infrastructure or I/O tangled with pure logic. Keep co-changing responsibilities together. Name packages by purpose. Avoid utils, speculative layers and import cycles. Embed only within the owning directory tree.

Move state, locks, methods and tests together. Never copy used locks. Verify new wiring in isolation and through callers.

## Public contracts

- Start concrete. Accept minimal consumer-owned interfaces, including for test seams. Deliberate provider extension points are fine. Return concrete types unless callers need hidden interchangeable implementations. Consider functions or real dependencies before fakes.
- Open stateful resources once per instance. Define cleanup, consistency and concurrency guarantees. Avoid mutable globals and singletons.
- Prefer pkg.New or pkg.NewX to disambiguate. Avoid package stutter and redundant Get. Preserve ID, HTTP and URL. Name interfaces by capability, e.g. Reader.
- Require demonstrated reuse or a general public API for generics. Similar methods alone seldom justify generic repositories. Keep machinery private where possible. Prefer cmp.Ordered over custom ordering constraints.

## Variable names

Name by local role. Start with one word. Shorten for small scopes or frequent use. Qualify across wider scopes or similar values (`apiSrv`, `adminSrv`). Drop redundant context and types (`users` over `userSlice`) unless distinguishing forms (`ageText`, `age`).

Use the short names in the Write workflow and below when clear, even if neighbors spell them out. Avoid invented abbreviations.

- Outgoing request `req`, response `resp`.
- Configuration `cfg`, context `ctx`, database `db`, connection `conn`, client `client`, repository `repo`, directory `dir`, message `msg`.

Explicit rules and Go idioms win. Use obvious single letters like `i` for indices and `w`, `r` in HTTP handlers. Keep receivers consistent, usually one or two letters. Rename only touched code. Treat deviations as optional unless ambiguous or against project rules.

## Construction

Prefer useful zero values and literals. Protect invariants. Use constructors for defaults, validation, resources and explicit dependencies. Read flags, environment and files at the boundary. Group settings, centralize defaults and validate early. Use functional options only for simpler extension or behavior data cannot express. Define interactions.
