# Naming recommendations

The [baseline](report.md) covers five distinct packages per naming rule. A behavioral cut requires five different passing cases on each model with no failures or gaps. Every rule had a verified failure on Sol. Keep all behavior.

| ID | Source lines | Recommendation | Reason |
| --- | --- | --- | --- |
| P1 | 1 to 6 | Replace the standalone skill header with a section in the testing reference. Route writing, renaming and review through the existing skills. | The user chose a shared reference. The plugin already has separate testing, implementation and review entry points. |
| P2 | 11 to 18 | Keep one example each for functions, methods and scenarios. | The method example can show both a lowercase method and an initialism. One scenario example shows both separators. This is an editorial proposal. The baseline did not compare example counts. |
| P3 | 8 to 20 | Keep repository precedence, declaration lookup, function and method spelling, scenario suffixes and subtest preservation. | See the [criterion results](results.csv). Neither skipped checks nor successful compilation establish compliance. |

The [supplied instructions](https://github.com/typisttech/tt-agent-plugins/blob/d1404bd41af7c3a020415231152724b4fb675d04/plugins/go-checks/skills/go-test-names/SKILL.md) take 20 lines, about 227 tokens. P1 and P2 together would use 9 lines, about 155 tokens. That saves 11 lines and about 72 tokens. Comparing only the original body gives 15 lines and about 185 tokens. These estimates use four characters per token and exclude changes to routing text.
