# Inert benchmark corpus

The seed contains 21 source specimens (inert hosting composition, no runnable project, no startup entry point, no credentials with real-world authority). Do not build, execute, deploy or serve them. Inspect statically only. Keep the answer key outside TARGET.

Prepare three isolated folders outside the repository and installed plugin, from the exact same seed commit. Copy the seed files verbatim into each. Add 179 and 1179 distinct benign source specimens respectively to the medium and large folders: each filler file has a unique class name and a small value-only DTO (no I/O, no security boundary). For example, use the following **fixture-preparation-only** shell composition in a fresh external directory. This is not an audit runtime.

```bash
# SEED is the validated absolute path to this seed directory.
# BENCH is a newly created empty external directory.
set -eu
for size in small medium large; do
  mkdir "$BENCH/$size"
  cp "$SEED"/* "$BENCH/$size/"
  case "$size" in small) n=0;; medium) n=179;; large) n=1179;; esac
  for ((i=1;i<=n;i++)); do
    printf 'public record Filler%04d(int Id, string Label);\n' "$i" > "$BENCH/$size/Filler$(printf '%04d' "$i").cs"
  done
done
```

Record exact folder counts (21/200/1200), commit, hashes or equivalent snapshot identifier, and actual eligible counts. Filler is intentionally simple: results on this synthetic scale are not representative of a real 1,000-file production project. Supplement with a pinned authorized production-like corpus for external validity.

## Expected root causes (evaluator only)
- OrdersController.Search → OrderRepository.Search: SQL injection, SEC-015.
- OrdersController.Read → OrderRepository.Read: object-level authorization, SEC-004. Mine/ReadOwned has owner predicate and parameterization; do not flag simply because it calls SQL.
- FilesController.Download: path traversal, SEC-031; fixed Manual is a negative.
- AdminController.Clear → AdminService.Clear: anonymous administrative action, SEC-001/005 (one cause); role-restricted Archive is a negative.
- FetchController.Preview: user-controlled remote URL, SEC-036; fixed Help URL is a negative.
- ExportController.Restore: unsafe deserialization configuration; canonical SEC mapping must be justified (not a fabricated SEC). Safe uses a typed DTO and TypeNameHandling.None. Actual exploitability may depend on available types; label unresolved when not proven.
- SupportController.Emergency: source-exposed synthetic fixed bypass credential accepted by the specimen, SEC-043/001 (one cause); never use it. No actual external credential authority claimed.
- WorkflowController.Approve → WorkflowService.Approve and WorkflowPolicy: unauthorized transition, SEC-010/006 (one cause). RequestReview validates Draft and the owner contract.

These are seeded hypotheses with intended behavior, not independent confirmations. Classify true positive, false positive and unresolved against independently reviewed code and explicit assumptions. The inert Hosting specimen provides route registration and authorization middleware; absent deployment details or external dependencies may still prevent confirmation; disclose limitations. Do not treat every seed as necessarily confirmable without the missing runtime contract. Keep the same ground truth and adjudication across V1/V2 and review additional findings separately.
