# TODO

## Approved work

- [x] 3. `version` / `static if` support
  - [x] TOK_VERSION keyword + C-mode demotion
  - [x] version identifier set in TCCState, predefined per target
  - [x] `-version=Name` CLI option
  - [x] parser: `version (X)`, `version = X;`, `static if (expr)`, else branches
  - [ ] tests + docs (tests 094/095 added; docs pending)
- [x] 7. Move linearity warnings (warnings only, not errors)
  - [x] moved-state tracking keyed by symbol, per function
  - [x] warn on use-after-move and double move; clear on reassignment / scope exit
  - [x] conservative merge at branches and loops (via scope-exit cleanup)
  - [x] tests + docs
- [x] 8. DLL search beyond CWD
  - [x] inspect current DLL resolution
  - [x] add exe-dir + PATH search on Windows (export-table pre-check before LoadLibrary)
  - [x] test with raylib example

## Questions / deferred

- [ ] Merge latest upstream TinyCC changes (needs manual port: no shared git history)
- [ ] Preprocessor-free goal: document what remains
- [ ] Item 9 (labeled break/continue): user does not care now
- [ ] Item 4 (Zig-like generics): declined for now
