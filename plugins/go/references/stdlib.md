# Standard library choices

## Collections and sequences

Preserve sort stability and the ordering of equal elements when callers rely on them. Keep the slice returned by operations that shorten it. Check for shared backing arrays, shallow copies and differences between nil and empty collections.

Map order is unspecified. Sort keys when output must be deterministic. For lazy sequences, stop as soon as `yield` returns false. Document single-use streams. Prefer slices for indexing or repeated traversal.

`cmp.Or` chooses the first nonzero value. Arguments evaluate eagerly. Use only when zero means absent. Use `sync.OnceValue` or `sync.OnceValues` when concurrency-safe lazy initialization should cache one result, including any returned error. Concurrent first callers may wait during initialization. Initialize required dependencies before advertising readiness; defer expensive optional setup only when access patterns or measurements justify first-call cost. Use an explicit retry and lifetime design when failures should be retried or initialization depends on request-specific cancellation; do not cache a transient error indefinitely by accident.

## Input and output

- Prefer `os.OpenRoot` and operations on the resulting `*os.Root` for confinement. Close the handle. Validate portable names separately. Lexical cleaning alone cannot prevent symlink escape. Check platform and method limitations, including mounts, devices and special files.
- Use `omitzero` for JSON zero values such as `time.Time{}` when omission matches the wire contract. For strict new decoding prefer `encoding/json/v2` when available. It rejects duplicate names and invalid UTF-8 by default. The original API retains permissive behavior. Test field matching, nil collections, omission and existing serialized forms before migrating. Match decoding error types.
- Clone borrowed URLs and query parameters before mutation. Copy each query value slice too.

## Randomness and reflection

Use `crypto/rand` for secrets. For simulations use `math/rand/v2` with an explicit seed when results must be repeatable.

Check the reflected kind before calling methods that require a specific kind.
