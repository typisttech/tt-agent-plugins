# Errors and cleanup

Return early. Add operation and resource context once. Use lowercase messages without final punctuation, sensitive data or redundant failure prefixes. Preserve cause identity deliberately. Translate private driver failures into domain errors at public boundaries.

Reuse one sentinel per condition. Use typed errors for structured data. Match through wrappers by identity or type. Preserve consequential flush and close failures alongside the primary error. Check exact sentinel contracts before joining.

Defer cleanup after successful acquisition. Explain non-obvious ignored errors. Return errors for bad inputs and operational failures. Reserve panic for broken invariants or programmer mistakes. Recover only at deliberate isolation boundaries or tightly scoped implementation details.
