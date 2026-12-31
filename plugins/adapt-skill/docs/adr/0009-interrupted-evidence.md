# Keep verified failures from interrupted runs

A launch limit or provider outage can interrupt a run after a grader has verified a failure. Discarding that failure could make a later pass appear conclusive. Keep the attempt with the interrupted run so it can block a pruning cut, but never use partial passes for coverage or resume the run.
