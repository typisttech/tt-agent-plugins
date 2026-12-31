# Measuring performance

Match inputs, toolchain, hardware, flags, CPU settings and load. Separate correctness and race checks. Use exactly `for b.Loop() { ... }` without b.N. Keep unrelated setup outside. Reset mutable inputs for equivalent work.

Run `go test -run='^$' -bench='^BenchmarkParse$' -benchmem -count=10 ./parser` before and after without profiling. Keep artifacts separate outside tracked files. Compare time, bytes and allocations per operation with benchstat or report distributions and uncertainty.

- CPU → -cpuprofile cpu.out then go tool pprof -top cpu.out. Compare flat and cumulative costs.
- Memory → -memprofile mem.out. Compare churn and retention.
- Contention → -blockprofile or -mutexprofile with filenames. Record -trace trace.out separately for go tool trace trace.out.
- Escape → go test -gcflags=-m ./parser then confirm impact with -benchmem.

Report commands, conditions, results, variance, uncertainty and trade-offs across latency, throughput, memory and correctness.
