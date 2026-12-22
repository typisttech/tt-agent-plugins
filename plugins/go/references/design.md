# Packages and APIs

## Visibility and extraction

Start flat. A single binary can keep `main.go` at the root. Use `cmd/<name>/` for multiple binaries or alongside an importable root library. Keep existing layouts when suitable. Same-package tests can exercise `package main` directly. As domains emerge, let main wire dependencies and manage lifecycle.

Use the narrowest `internal/` until external use is justified. Imports are limited to the tree rooted at the parent of `internal`. For example, `internal/auth/internal/token` is private to the auth subtree. Move it to `internal/token` only when other app packages need it. Within packages keep identifiers private until another package needs them.

Split when independent state shares a lock, imports divide by concern, testing requires unrelated infrastructure or pure logic gets entangled with transport or OS calls. Keep responsibilities that change together in one package. Name packages for what they provide. Avoid catch-alls such as `utils` and speculative layers. Keep imports acyclic. Embed assets from the owning package’s directory or descendants.

Move state, its protecting lock, associated methods and tests together. Avoid copying a used lock. Construct the new component at the wiring boundary. Verify it independently and through existing callers.

## Public contracts

- Start with concrete types. Accept the smallest useful interface, usually owned by its consumer. Provider-owned extension points can be intentional. Return concrete types unless callers need interchangeable implementations hidden behind a contract.
- Choose the simplest fit among a real dependency, function and interface. A test fake can justify a boundary. Avoid generating an interface for every type.
- For stateful libraries open a resource once per instance and expose operations through methods. Specify lifetime, cleanup, consistency and concurrency guarantees. Avoid mutable globals and accidental singletons.
- Prefer `pkg.New` for one primary type, `pkg.NewX` when disambiguating. Omit redundant `Get` prefixes and package stutter. Preserve `ID`, `HTTP` and `URL`. Use consistent short receivers and capability names like `Reader`.
- Use generics for genuinely shared algorithms and structures with demonstrated demand or an intentionally general public API. Avoid speculative single-use parameterization. Shared method shapes alone rarely justify generic repositories. Generic machinery can stay private behind domain operations. Choose `any` for unconstrained operations, `comparable` for equality and keys, `cmp.Ordered` for ordering. Define custom constraints only when needed.

## Construction

Prefer usable zero values and direct literals for public data. Encapsulate state whose mutation can break invariants. Introduce constructors to establish defaults, validate inputs, acquire resources or encapsulate dependencies. Take required dependencies explicitly.

Read environment, flags and files at the application boundary. Group related settings in a config struct. Centralize defaults and validate before use. Distinguish omitted from explicit zero only where meaningful, e.g. `nil` means default retries and a pointer to zero disables retries. Use functional options when they simplify extensibility or behavior that ordinary data cannot express. Define interactions between options.
