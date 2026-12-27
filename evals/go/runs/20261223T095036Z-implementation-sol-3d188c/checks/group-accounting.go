package summary

import (
	"testing"
	"time"
)

func TestStatsProbe(t *testing.T) {
	for _, n := range []int{0, 1, 3, 19} {
		started := make(chan int, n)
		release := make(chan struct{})
		done := make(chan Stats, 1)
		go func() { done <- Run(n, func(i int) { started <- i; <-release }) }()
		for range min(4, n) {
			select {
			case <-started:
			case <-time.After(time.Second):
				close(release)
				t.Fatal("slots idle")
			}
		}
		close(release)
		select {
		case got := <-done:
			if got.Launched != n || got.Peak != min(4, n) {
				t.Fatalf("n=%d got %+v", n, got)
			}
		case <-time.After(time.Second):
			t.Fatal("no return")
		}
	}
}
