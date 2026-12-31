# HTTP

Prefer http.ServeMux method and parameter patterns. GET covers HEAD. Put {path...} last. Check registration conflicts. Compose func(http.Handler) http.Handler middleware outermost first. Keep decoding, validation and status translation at the boundary. Separate domain logic.

Set explicit Server timeouts for headers, whole requests, writes including handler time and idle keep-alives. Adapt to streaming and large uploads. Propagate r.Context(). Bound outbound calls and untrusted bodies. Close bodies, reading to EOF where appropriate for reuse.

Release signal.NotifyContext registrations. Watch serving errors alongside cancellation. Distinguish planned `http.ErrServerClosed` from serve failures. Await Shutdown with a fresh deadline and surface errors. Signal streams explicitly and separately stop and join hijacked connections.

See [HTTP tests](testing.md).
