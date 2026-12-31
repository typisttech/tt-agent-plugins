# Standard library choices

Preserve required sort stability. `sort.Slice` may reorder ties. Watch for shared backing arrays, shallow copies and nil vs empty. Use sync.OnceValue for a single concurrent lazy result.

- Confine filesystem access with os.OpenRoot. Close it. Validate portable names separately. Lexical cleaning cannot prevent symlink escape. Check platform, method, mount, device and special file limits.
- Use omitzero when omission matches the contract. For strict new decoding prefer encoding/json/v2 where available. Unlike v1 it rejects duplicate names and invalid UTF-8 by default. Check field matching, nil collections, omission, existing wire forms and decoding error types before migrating.
- Clone borrowed URLs and query maps including value slices before mutation.
- Use crypto/rand for secrets and explicitly seeded math/rand/v2 for repeatable simulations.
- Check reflected kinds before kind-specific operations.
