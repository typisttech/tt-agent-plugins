# Measuring performance

Use representative input sizes and a stable workload. Keep toolchain, machine, build flags, CPU settings and competing load comparable. Measure the original and modified code separately from race checking. Avoid benchmarking setup unless it is part of the operation.

On Go 1.24+ spell the benchmark loop exactly `for b.Loop() { ... }`. Keep setup outside and avoid a `b.N` counter in the same benchmark. On older versions loop over `b.N`, reset the timer after setup and retain results in a sink where necessary. Ensure each iteration performs equivalent work, especially for mutable input.

```sh
go test -run='^$' -bench='^BenchmarkParse$' -benchmem -count=10 ./parser > before.txt
# Repeat after the change, writing after.txt
benchstat before.txt after.txt
```

Use separate output paths outside tracked files. Compare time, bytes and allocations per operation and inspect variation. If `benchstat` is unavailable report the sample distribution and uncertainty.

| Question | Probe |
| --- | --- |
| Where is CPU time spent? | Add `-cpuprofile cpu.out` to a focused benchmark, then `go tool pprof -top cpu.out`. Inspect cumulative and flat costs. |
| Allocation churn or retained memory? | Use `-memprofile mem.out`. Compare `go tool pprof -alloc_space mem.out` with `-inuse_space`. |
| Blocking or lock contention? | Use `-blockprofile` or `-mutexprofile` with an output filename. Capture `-trace trace.out` separately and inspect with `go tool trace trace.out`. |
| Why did an allocation escape? | Inspect `go test -gcflags=-m ./parser` and confirm the impact with `-benchmem`. |

Keep measurement artifacts isolated. Profile to explain results and rerun clean benchmarks to quantify them. Check regressions in latency, memory and correctness alongside throughput.
