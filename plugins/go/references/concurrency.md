# Concurrency

Keep work synchronous unless concurrency helps. Prefer one owner and explicit communication over shared mutation. Use the simplest mechanism that expresses the constraint.

| Need | Approach |
| --- | --- |
| Independent batch with errors | `errgroup.WithContext` and a positive `SetLimit` |
| Unequal costs against a budget | `golang.org/x/sync/semaphore.Weighted` with cancellable acquisition and paired release |
| Persistent worker state, explicit queue or measured reuse benefit | Fixed workers with a shutdown path |
| Completion only | `sync.WaitGroup.Go` on Go 1.25+ for functions that cannot panic. Earlier, `Add` before launching and `defer Done` inside. |
| Independent flag or counter | Typed atomics from Go 1.19 |
| Shared invariant where ownership transfer complicates the design | Keep state and mutex together. Prefer `Mutex` unless `RWMutex` has demonstrated value. |

Avoid copying synchronization values after use or holding locks through slow I/O and unknown callbacks.

## Bounded work

Configure the limit before launching work. `g.Go` blocks the submitting goroutine when full. A limit of ten allows ten active group functions, with a new goroutine per accepted task over time. Nested submissions can deadlock if every slot waits for another slot. Zero blocks all submissions. Cancellation alone cannot interrupt admission.

Stop scheduling on cancellation, check the derived context inside admitted tasks and pass it to blocking operations. Always join started tasks. `g.Wait()` returns the first worker error and cancels the derived context even on success. If the caller canceled and no worker returned an error, check the original context as required by the contract.

Before Go 1.22, copy captured loop variables inside the loop. From 1.22, loop variables declared with `:=` are per-iteration. Assignment with `=` still reuses variables.

## Lifetime

Pass non-nil `ctx context.Context` first. Propagate deadlines and call returned cancel functions. Keep request-scoped metadata in context and pass dependencies explicitly. Keep request contexts out of long-lived structs. For work that must outlive a request, `context.WithoutCancel` (1.21+) retains values but removes cancellation and deadlines. Give that work its own bound and shutdown owner.

Identify who stops and joins each goroutine. Let the producer or coordinator close a channel after the final send when receivers need an end signal. Handle early consumer exit with cancellation-aware sends and receives. Size buffers for actual backpressure needs.

## Timers

Use nonblocking `select` for readiness. With synchronous timer channels, `Stop` and `Reset` prevent later receipt of stale values. Go 1.23 introduced this for main modules declaring 1.23+, subject to the runtime setting through 1.26. Go 1.27 always uses synchronous timer channels. For older asynchronous semantics coordinate a single receiver, stop and drain any outstanding value before reset. An unconditional drain can hang. `AfterFunc` callbacks require separate coordination. Tickers may drop ticks and stopping one leaves its channel open.
