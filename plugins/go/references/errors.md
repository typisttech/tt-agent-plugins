# Errors and cleanup

Return early. Add actionable operation and resource context once, e.g. `fmt.Errorf("load policy %q: %w", name, err)`. Use lowercase messages without trailing punctuation or redundant failure prefixes. Keep sensitive values out.

Wrapping with `%w` exposes the cause to callers. Preserve inspectable causes deliberately. Translate driver-specific failures to domain errors at public boundaries when driver identity must remain private. Log once where the failure is handled.

- For a distinguishable condition, declare one sentinel and reuse it. Match wrapped values with `errors.Is`. Recreating the same message loses identity.
- For structured failure data, use a typed error. On Go 1.26+ use `errors.AsType[*fs.PathError](err)`. Earlier, declare `var target *fs.PathError` and pass `&target` to `errors.As`. Avoid matching text.
- On Go 1.20+ use `errors.Join` for independent failures. Preserve consequential flush and close errors alongside the primary failure. In a function with a named error result, a deferred closure can assign `err = errors.Join(err, f.Close())` when wrapping is acceptable. Check exact sentinel contracts before changing error shape.

Defer cleanup after successful acquisition. Defers run at function return, so scope per-item resources in a helper inside large loops. Explain non-obvious ignored errors. Use ordinary errors for invalid input and operational failures. Reserve panic for broken invariants or programmer mistakes. Recover only at deliberate isolation boundaries or within a tightly scoped implementation.
