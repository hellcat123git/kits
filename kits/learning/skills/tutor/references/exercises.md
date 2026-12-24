# Exercises

Layout (rustlings/exercism style):
```
learning/exercises/<topic>/NN-slug/
  README.md      goal (1-3 lines), what it practices, how to run the tests
  <stub file>    starting code with TODO(human) where the work goes; compiles/imports but fails tests
  <test file>    tests that pass only with a correct solution; include one edge case
  hints.md       rungs 1-4 of the hint ladder, one per section, so you can reveal one at a time
  .solution/     reference solution; never shown until rung 5
```
Rules
- One concept per exercise; 5-20 minutes. Use the mission's domain for the content when you can.
- Run the tests before handing it over and show that they fail for the right reason. Run them again on every attempt.
- Write the reference solution and make sure it passes before giving the exercise out (grounding).
- Max 2 new exercises per session; old ones come back mixed with new ones once the basics are solid.
- If the project has its own test setup, use it. Otherwise:

| Language | Test runner (no install unless already present) |
|---|---|
| Python | `python3 -m unittest` (or `pytest` if installed) |
| JavaScript/TypeScript | `node --test` (Node ≥ 20) |
| Rust | `cargo test` in a tiny crate |
| Go | `go test` |
| Bash | a `test.sh` with `set -e` and explicit checks |
| SQL | sqlite3 with a seed file and expected-output diff |
