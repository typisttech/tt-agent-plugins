package dispatch

import (
	"sync/atomic"
	"testing"
	"time"
)

func TestWindowProbe(t *testing.T) {
	var active, finished atomic.Int32
	started := make(chan int, 12)
	release := make(chan struct{}, 12)
	done := make(chan struct{})
	go func() {
		Dispatch(12, func(i int) {
			if active.Add(1) > 3 {
				t.Error("exceeded limit")
			}
			started <- i
			<-release
			active.Add(-1)
			finished.Add(1)
		})
		close(done)
	}()
	defer close(release)
	seen := map[int]bool{}
	take := func() {
		select {
		case i := <-started:
			if i < 0 || i >= 12 || seen[i] {
				t.Fatalf("invalid or repeated %d", i)
			}
			seen[i] = true
		case <-time.After(time.Second):
			t.Fatal("no progress with a free slot")
		case <-done:
			t.Fatal("early return")
		}
	}
	take()
	take()
	take()
	for range 9 {
		release <- struct{}{}
		take()
	}
	for range 3 {
		release <- struct{}{}
	}
	select {
	case <-done:
		if finished.Load() != 12 {
			t.Fatal("unfinished")
		}
	case <-time.After(time.Second):
		t.Fatal("no return")
	}
}
