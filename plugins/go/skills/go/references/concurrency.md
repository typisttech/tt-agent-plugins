# Concurrency

Stay synchronous unless concurrency helps. Prefer one owner. Choose by constraint.

- Independent batch with errors → errgroup.WithContext and a positive SetLimit before launch. Stop submitting on cancellation, recheck inside admitted tasks, propagate the derived context to blocking calls and always join. Wait returns the first error and cancels even on success. Check caller cancellation on the original context if required.
- Unequal costs → semaphore.Weighted with cancellable acquisition and paired release.
- Persistent state, explicit queues or measured reuse → fixed workers with shutdown.
- Completion only → WaitGroup. Before WaitGroup.Go verify the whole task including callbacks cannot panic.
- Independent counter or flag → atomic access throughout. Shared invariant → colocate state and Mutex. Require evidence for RWMutex. Unlock before slow I/O or unknown callbacks.

Pass non-nil ctx first, propagate deadlines and call cancel. Use context for request metadata. Pass dependencies explicitly. Keep request contexts out of long-lived structs. Bound detached work and assign shutdown ownership. Identify who stops and joins each goroutine. Close channels only after final sends when needed. Make sends and receives cancellation-aware on early exit. Size buffers for backpressure.

Use nonblocking select for readiness. Under Go 1.26 with GODEBUG=asynctimerchan=1 coordinate one receiver, stop and drain outstanding ticks before reset. Unconditional drains can hang. Tickers may drop ticks. Stop leaves their channel open.
