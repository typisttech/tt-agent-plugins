# Version index

Check the [effective minimum](project.md) before adopting an idiom. Use the latest compatible form. Preserve older forms when required by supported builds.

| Since | Language, library and testing features |
| --- | --- |
| 1.17 | `//go:build` constraints |
| 1.18 | Type parameters, `any`, native fuzzing |
| 1.19 | Typed atomics |
| 1.20 | `errors.Join` |
| 1.21 | `slices`, `maps`, `cmp`, `min`, `max`, `clear`, `log/slog`, `context.WithoutCancel`, `sync.OnceValue` |
| 1.22 | Integer range, per-iteration declared loop variables, method and wildcard ServeMux patterns, `Request.PathValue`, `math/rand/v2`, `slices.Concat`, `cmp.Or` |
| 1.23 | Range over functions, `iter.Seq` and `Seq2`, `maps.Keys` and `Values`, `slices.Collect`, `Values` and `Sorted`, `go vet` stdversion analyzer |
| 1.24 | Generic type aliases, `os.Root`, JSON `omitzero`, `t.Context()`, `t.Chdir()`, `b.Loop()` |
| 1.25 | `sync.WaitGroup.Go`, stable `testing/synctest`, `Root.Rename` |
| 1.26 | `new(expr)`, self-referential type constraints, `errors.AsType`, `slog.NewMultiHandler`, reflection iterators, `ArtifactDir`, expanded `go fix` |
| 1.27 | Generic methods, promoted literal keys, broader function inference, `uuid`, `strings.CutLast` and `bytes.CutLast`, URL and query clones, `(*rand.Rand).N`, `encoding/json/v2`, `synctest.Sleep`, `httptest.NewTestServer`, `goroutineleak` profile, default `stdversion` in `go test` |

## Migration details

- Use `for i := range n` for equivalent integer counts when evaluating the bound once preserves behavior. Check [loop captures and timers](concurrency.md) separately.
- Use generic aliases to preserve type identity. From 1.26 a constraint may refer to its own generic type, e.g. `type Adder[A Adder[A]] interface { Add(A) A }`. Use `new(0)` to distinguish explicit zero from absence. Earlier, take the address of a local.
- On 1.27 concrete methods may introduce type parameters. Interface methods cannot introduce their own type parameters or be implemented by generic methods. Earlier, use package-level generic functions. For promoted fields in literals, older versions must initialize the embedded value explicitly. When assigning or converting a generic function to a matching function type, older versions may require explicit type arguments.

`stdversion` checks standard library symbols. Also check syntax, runtime behavior and compatibility tests. Verify unfamiliar and later features with `go doc` on the relevant release, [release history](https://go.dev/doc/devel/release), [specification](https://go.dev/ref/spec), [modules](https://go.dev/ref/mod), [standard library](https://pkg.go.dev/std) and [Go review guidance](https://go.dev/wiki/CodeReviewComments).
