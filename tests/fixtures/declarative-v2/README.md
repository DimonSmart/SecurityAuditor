# Declarative V2 benchmark seed

`seed/` contains 25 inert source/configuration specimens. `tests/benchmark/prepare_corpus.py` combines these with three exact byte-boundary files and two real repository source files, then adds unique value-only DTOs. It produces isolated targets with exactly 30, 250 and 1,200 files.

The generated targets contain no README, answer key, labels or benchmark harness. The answer key is stored separately at `tests/benchmark/ground-truth.json`; do not copy it into any target or include it in agent assignments. Audit targets are read-only and must never be built, executed or served.

The seed mixes ordinary records, enums and constants; configuration; controllers and services; defensive code; sensitive DTO fields; direct and cross-file security hypotheses; explicit negative controls; and the `16383`, `16384` and `16385` byte routing boundaries. It is an inert source corpus, not a runnable application. Treat each seeded issue as a hypothesis and record unresolved runtime assumptions instead of claiming unsupported exploitability.
