# Structured logging

Prefer log/slog. Inject *slog.Logger into reusable components. Simple apps can use package calls. Use With for shared fields, Group for related fields and InfoContext and peers for request-aware handlers.

Debug for diagnostics, Info for lifecycle events, Warn for recoverable problems needing attention, Error for failures needing investigation. Log errors once where handled.

Exclude credentials, authorization headers, raw bodies and personal data. Implement slog.LogValuer for sensitive types. Check nested values, formatting and errors separately. Redact every destination of slog.NewMultiHandler, enabled if any child is enabled.
