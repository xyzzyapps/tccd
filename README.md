# dmm

A TinyCC fork that compiles a BetterC dialect (`.dmm` / `.rfc`).

**Start here:** [doc/TUTORIAL.md](doc/TUTORIAL.md)

Language spec: [doc/SPEC.md](doc/SPEC.md) · Grammar: [doc/dmm_grammar.ebnf](doc/dmm_grammar.ebnf)

## Features

- Nested comments `/+ +/`, raw strings `r"..."`, heredocs `q{...}`
- `import pkg.name;` (no C preprocessor in dialect files)
- D-style `cast(T)`, `T[N]` arrays, slices `T[]` / `a[i..j]`, bounds checks on by default
- `class` / `struct` methods; call with `r:scale(2)` (also `.` / `->`)
- Out-of-line `Class::method`, colon UFCS on function-pointer fields
- `defer`, `assert`, nested functions, typed `lambda`, `=>` shorthand
- `pointer`, `string`, `null`, `auto`, `T?`, `move T*`, refined types (`.rfc`), struct invariants
- `export`, undeclared dynamic symbols, `-trace`, `-check-leaks`
- `version (X)` / `static if (expr)`, `-version=Name`, move-linearity warnings, `-no-refine-check`
- function contracts (`in` / `out (result)`) and runtime `assert`

## Build and run

```powershell
cmake -B build
cmake --build build --config Release
build/Release/dmm.exe run examples/064_ex1.dmm
```

```powershell
dmm build file.dmm
dmm run file.dmm
```

Tests: `python scripts/run_ported_tests.py`
