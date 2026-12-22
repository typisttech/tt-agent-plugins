# Structured logging

Use `log/slog` from Go 1.21 for new projects. Pass a `*slog.Logger` explicitly to reusable components. Package-level calls are acceptable for simple applications. Derive a child with `logger.With("request_id", id)` and use `slog.Group` for related fields. Use `InfoContext` and peers for handlers that read request metadata. Keep logger dependencies out of context.

Prefer stable messages and named fields. Use Debug for internal diagnostics, Info for meaningful lifecycle events, Warn for recoverable problems needing attention and Error for failed operations requiring investigation. Log an error once where handled.

Omit credentials, authorization headers, raw bodies and sensitive personal data. Implement `slog.LogValuer` for sensitive types, e.g. return `slog.StringValue("[REDACTED]")` from `LogValue`. Check nested values, formatted strings and error text separately.

On Go 1.26+ use `slog.NewMultiHandler` to fan out records. It is enabled if any child is enabled. Apply redaction to every destination.
