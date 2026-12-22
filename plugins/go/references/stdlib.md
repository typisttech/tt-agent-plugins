# Standard library choices

Check [versions](versions.md) for minimums and [project rules](project.md) before adding modules.

## Collections and sequences

Use `slices.Sort` for ordered elements and `SortFunc` with `cmp.Compare` for custom ordering. Check stability requirements. Capture the returned slice from `slices.Delete` and `Compact`. Both can mutate the underlying array. Compact removes consecutive duplicates. `slices.Clone` and `maps.Clone` are shallow. Check nil versus empty semantics before replacing helpers.

Map order is unspecified. Use `slices.Sorted(maps.Keys(m))` for ordered keys. Use `slices.Collect` to materialize an iterator. Prefer `iter.Seq` or `Seq2` for lazy or large sequences. Return immediately when `yield` returns false. Document single-use streams. Prefer slices for indexing or repeated traversal.

`cmp.Or` chooses the first nonzero value. Arguments evaluate eagerly. Use only when zero means absent. Use `sync.OnceValue` for concurrency-safe lazy initialization when a single cached result is intended.

## Input and output

- Prefer `os.OpenRoot` and operations on the resulting `*os.Root` for confinement. Close the handle. Validate portable names separately. Lexical cleaning alone cannot prevent symlink escape. Check platform and method limitations, including mounts, devices and special files.
- Use `omitzero` for JSON zero values such as `time.Time{}` when omission matches the wire contract. For strict new decoding prefer `encoding/json/v2` when available. It rejects duplicate names and invalid UTF-8 by default. The original API retains permissive behavior. Test field matching, nil collections, omission and existing serialized forms before migrating. Match decoding error types.
- `strings.CutLast` and `bytes.CutLast` split on the final occurrence. Check the found flag. Earlier, use `LastIndex` with an explicit missing case.
- Clone borrowed `url.URL` and `url.Values` before mutation using their `Clone` methods. On older versions copy each query value slice too.

## Other frequently missed APIs

- Prefer `math/rand/v2` for simulation, explicit seeded sources for repeatability and `crypto/rand` for secrets. Use `rand.N` for positive integer bounds and `r.N` on supported seeded generators.
- Prefer `uuid.New` for general IDs, `uuid.NewV7` for time-ordered IDs and `uuid.Parse` for user input. Handle parse errors without panicking.
- On supported versions range over `reflect.Type` methods `Fields`, `Methods`, `Ins` and `Outs` or `reflect.Value` methods `Fields` and `Methods`. Check the appropriate kind first.
