# HTTP

On Go 1.22+ use `http.ServeMux` for methods and parameters, e.g. `GET /users/{id}` with `r.PathValue("id")` or a final `{path...}` wildcard. GET also matches HEAD. Check route conflicts at registration. Compose middleware as `func(http.Handler) http.Handler`, outermost first. Keep decoding, validation and translation to status and response at the handler boundary. Separate substantial domain logic.

## Production lifetimes

- Configure `http.Server` explicitly. Choose `ReadHeaderTimeout` for slow headers, `ReadTimeout` for the full request, `WriteTimeout` accounting for handler time and `IdleTimeout` for idle keep-alives. Adapt to streaming and large uploads. Propagate `r.Context()` to downstream work.
- Reuse clients and transports. Bound calls with appropriate client timeouts or request deadlines. A non-success status can have a nil transport error. Check status, close the response body and read to EOF when appropriate for connection reuse. Bound untrusted bodies.
- Handle termination with `signal.NotifyContext` and release the signal registration. Watch serving errors as well as cancellation so bind failures surface immediately. Treat `http.ErrServerClosed` as expected during planned shutdown.
- Call `Shutdown` with a fresh bounded context and wait for draining before exiting. Surface shutdown errors. Signal long-lived streams explicitly and arrange separate shutdown and waiting for hijacked connections. Client cancellation alone may never arrive.

Test routing, status translation and cancellation using [HTTP test techniques](testing.md).
