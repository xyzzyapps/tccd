# TODO

## Approved work

- [x] 3. `version` / `static if` support (tests 094, 095; `-version=Name`)
- [x] 4. Negative-test support (.expect-exit / .expect-stderr-contains; tests 097-099)
- [x] 7. Refined array elements: `.rfc` now gets dialect array/slice syntax
  (array-of-refined and element checks covered by test 098)
- [x] 8. Predicate helper functions: predicates are parenthesized on replay,
  which avoids the bare-call codegen bug
- [x] 3b. `-no-refine-check` switch to disable runtime checks (test 099)

## Refinement follow-ups

- [x] 1. Panic diagnostics: file, line and refined type name
- [x] 9. Struct invariants (`invariant` members; checked on field stores,
  assignment, params, returns and casts; tests 100, 101)
- [x] 10. Function contracts (`in` / `out (result)` blocks; tests 102-104)
  - also fixed runtime `assert` (it was silently discarded before)

## Questions / deferred

- [ ] Item 9 labeled break/continue: user does not care now
- [ ] Item 4 Zig-like generics: declined for now
- [ ] Preprocessor-free goal: macros still expand in dialect files (`__LINE__`, `-DX`).
  Would need to disable macro expansion in dialect mode and add builtin replacements.
