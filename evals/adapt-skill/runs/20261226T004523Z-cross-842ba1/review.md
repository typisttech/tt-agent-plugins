# Independent runner review

The reviewer reproduced three gaps offline. All 13 existing tests passed. The tests do not cover these combinations.

| Priority | Reproduction and impact | Suggested change |
| --- | --- | --- |
| High | [Preflight](https://github.com/typisttech/tt-agent-plugins/blob/cbfa0201bd94db95ae90b5f128587e96c6dd74b5/plugins/adapt-skill/skills/adapt-skill/scripts/benchmark.py#L352) accepted a pinned install containing a readable `evals/answers.md`. Matching the source hash proves identity but leaves the answers accessible. | Install a reviewed distribution that excludes grading material. Test both the source inventory and what the session can read. |
| High | After preparation the reviewer changed the fixture and added a private home `AGENTS.md`. The preview contained the extra instructions. [Launch](https://github.com/typisttech/tt-agent-plugins/blob/cbfa0201bd94db95ae90b5f128587e96c6dd74b5/plugins/adapt-skill/skills/adapt-skill/scripts/benchmark.py#L504) still reached mocked inference because it compared only skill trees, skill names and runtime. | Recheck the frozen workspace, including untracked files and modes, and compare project and user instructions against approved inputs immediately before launch and in the actual session. |
| Medium | A [trace rule](https://github.com/typisttech/tt-agent-plugins/blob/cbfa0201bd94db95ae90b5f128587e96c6dd74b5/plugins/adapt-skill/skills/adapt-skill/scripts/benchmark_grading.py#L34) required activation and an ordered audit and review, and prohibited publishing. Activation plus a single publish action scored a pass. | Reject mixed trace rules at freeze time or require every specified constraint to pass. |

## Controls for this run

The private marketplace used the working plugin without its evals directory. The host compared its file hashes and executable bits with every install. Immediately before each launch the driver checked the sole fixture file against the frozen contents, required a clean Git workspace with no extra entries and checked for home instruction files. The driver used manual rubrics and reported activation separately. These measures apply to this run only. The general runner still needs fixes.
