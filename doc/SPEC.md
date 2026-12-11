# DMM Language Specification

**Version:** 1.0  
**Tests:** `python scripts/run_ported_tests.py` (`000`–`106`)  
**Kept alongside this spec:** [TUTORIAL.md](TUTORIAL.md), [dmm_grammar.ebnf](dmm_grammar.ebnf), [CodingStyle](CodingStyle)

This is the language spec and feature audit. Dialect syntax is gated on `.dmm` / `.rfc`; `.c` stays C.

---

## 1. Source forms

| Input | Mode |
|-------|------|
| `*.rfc` | Canonical dialect (`is_d_lang`) |
| `*.dmm` | Same dialect |
| `*.md`, `*.rfc.md`, `*.dmm.md` | Literate: fenced `rfc` / `dmm` / `betterc` / `d` |
| `*.c` | Strict C (dialect keywords are identifiers) |
| `*.d` | Not D source |

`#` preprocessor directives are a compile error in dialect files. Use `import pkg.name;` → `import/pkg/name.dmm` (idempotent).

Vs standard D: no `version` / `static if`; no `.d` activation; array init uses `{ }` not `[ ]`; pointer members use `->` not auto-deref `.`; `sizeof(x)` not `x.sizeof`; no `extern(C)` blocks (C ABI is default).

---

## 2. Feature matrix

### Lexical

| Feature | Status | Tests |
|---------|--------|-------|
| Nested comments `/+ +/` | **Works** | `001` |
| `#` preprocessor | **Banned** | |
| Raw strings `r"..."` | **Works** | `073` |
| Heredocs `q{...}` / `q"..."` / `q\|...\|` | **Works** | `074` |
| Kebab-case (`a-b` → `a_b`) | **Works** | `075` |
| Literate Markdown | **Works** | `077` |

### Modules & linkage

| Feature | Status | Tests |
|---------|--------|-------|
| `module name;` | **Works** | skipped |
| `import pkg.name;` | **Works** | |
| `export` | **Works** | `055` |
| `asmalias a = b;` | **Works** | `065` |
| Undeclared PE symbols | **Works** | IAT + trampoline; `056` |
| Missing-symbol stub | **Works** | runtime exit |
| `cast(T)undeclared_fn(...)` | **Works** | overrides default `int` return |

### Types

| Feature | Status | Tests |
|---------|--------|-------|
| `bool` / `true` / `false` | **Works** | `093` |
| `cast(T) expr` / `cast(T){...}` | **Works** | C casts banned; `053`, `054` |
| `T[N] name` arrays | **Works** | C `T name[N]` banned; `050` |
| Slices `T[]`, `a[i..j]` | **Works** | `{length, ptr}`; `062` |
| Bounds checking default-on | **Works** | |
| `pointer` → `void*` | **Works** | `093` |
| `string` → `const char*` | **Works** | `093` |
| `null` | **Works** | `080`, `093` |
| `auto x = e` | **Works** | `093` |
| `T?` nullable | **Works** | `.value`, `!`; `080` |
| `fnptr` | **Works** | `081` |
| `move T*` | **Works** | transfer; use-after-move warnings; `087`, `096` |
| `shared T*` | **Partial** | lexical warnings; `076` |
| `atomic` / `thread_local` / `alignas` / `alignof` | **Recognized** | |
| `class` | **Works** | synonym for `struct`; `092` |
| `refined T Name where (pred)` | **Works** | `089`, `090` |
| `invariant (pred)` in `struct` | **Works** | checked on field store / assign / param / return; `100`, `101` |
| VLAs `T[n]` with runtime `n` | **Banned** | use slices or `alloca` |

### Control flow & functions

| Feature | Status | Tests |
|---------|--------|-------|
| `assert(cond[, msg])` | **Works** | runtime check; `072` |
| `defer` | **Works** | `061` |
| `=>` shorthand | **Works** | `076` |
| Nested functions + capture | **Works** | locals before def; `086` |
| Typed `lambda (T x) => …` | **Works** | `075_test_lambda` |
| Enum switch exhaustiveness | **Works** | `076` |
| Optional `;` after `struct`/`enum` `}` | **Works** | `060` |
| `version (X)` / `static if (expr)` | **Works** | no scope; `094`, `095` |
| `in` / `out (result)` contracts | **Works** | `102`–`104` |

### Methods & operators

| Feature | Status | Tests |
|---------|--------|-------|
| Methods in `struct { }` | **Works** | `Struct_method(Struct *this, …)` |
| `obj.method(args)` / `ptr->method` | **Works** | `082`, `088` |
| `foo:method(args)` | **Works** | mangled method same as `.`; else fnptr UFCS `foo.method(foo, args)`; `091`, `092` |
| `Class::method` out-of-line | **Works** | `092` |
| `this->field` | **Required** | no auto-deref |
| `` a `+ b `` | **Works** | `operator_plus` etc.; `083`, `084` |

### Tooling

| Feature | Status | Tests |
|---------|--------|-------|
| `dmm build/run/compile` | **Works** | |
| `-json-errors` | **Works** | |
| `-trace` | **Works** | `078` |
| `-check-leaks` | **Works** | `079` |
| `-no-refine-check` | **Works** | disables refined-type runtime checks |
| DLL search beyond CWD | **Works** | exe dir + `PATH` (PE) |
| CMake x86_64 / i386 / arm / arm64 | **Works** | WIN32 / ELF / MACHO |

### Not implemented

Full D/Phobos/GC, `foreach`, templates/CTFE, ARC, auto-deref `this`, labeled break/continue, string `switch`, `>>>`, `~` concat, `.sizeof` / `.offsetof` / `.max`, `extern(C)` blocks, ELF IAT-style undeclared `.so` (dlsym only).

---

## 3. Syntax (normative)

See [dmm_grammar.ebnf](dmm_grammar.ebnf) for EBNF. Tutorial: [TUTORIAL.md](TUTORIAL.md).

```
module dotted.name;
import dotted.name;
export T f(...);
asmalias new = old;

T[N] a = { ... };
T[] s = a[i..j];
cast(T) expr
T? x;  x.value;  x!

T f(params) { } | => expr;
auto f = lambda (T x) => expr;

struct S { T m(); };     // or class
T S::m() { return this->x; }
obj.m(args);  ptr->m(args);
foo:m(args);             // method or fnptr-field UFCS
c = a `+ b;

defer stmt;
assert(cond[, "msg"]);
move T* p;  q = move p;
refined int Pos where (this > 0);
version (Windows) { ... } else { ... }
version = my_feature;
static if (sizeof(int) == 4) { ... }
int f(int x) in { assert(x > 0); } out (result) { assert(result > 0); } { ... }
```

Colon-call vs labels / `?:` / `case 1:`: only when the receiver is a struct or pointer-to-struct. Statement-start `ident:` is a label unless `ident` is a live struct variable.

---

## 4. Vs standard D BetterC (highlights)

| Topic | Standard D | dmm |
|-------|------------|-----|
| Extension | `.d` | `.dmm` / `.rfc` |
| Pointer members | `p.x` auto-deref | `p->x` |
| Array literals | `[1,2,3]` | `{1,2,3}` |
| Methods `this` | instance, `this.field` | `Struct*`, `this->field` |
| Nested fn | free capture | hoist + frame; capture before def |
| Constants | `enum int N = 4;` | `enum { N = 4 };` |
| Size | `int.sizeof` | `sizeof(int)` |
| Fnptr arrays | `int function()[n]` | `alias F = int (*)(); F[n] t;` |
| Export | attributes | `export` |
| Bounds | `-boundscheck` | default on |
| Slices | GC heap | stack `{length,ptr}` |
| `foreach` / `~` / Phobos | yes | no |

Windows streams: prefer `printf` / `fflush(null)` rather than assuming `stdout` is a simple global.

---

## 5. RefinedC

Erased ABI: `Name` has the same layout as `T`. Checks on init, assign, `cast(Name)`, and refined parameters. Failure: `__rfc_refine_check` then abort, reporting file, line and type name.

Struct invariants use the same runtime check machinery:

```rfc
struct Range {
    int lo;
    int hi;
    invariant (this.lo <= this.hi);
};
```

`this` is the struct value. The invariant is checked after a field store into the object, on whole-object assignment, when passed as a parameter, on return, and on casts. Predicates may call functions; `refined` predicates are evaluated parenthesized.

Refined values are checked as struct fields, array elements, slice elements, aggregate struct initializers, and through pointer stores, pointer parameters and heap arrays (`105`, `106`). Two limits: a field-store recheck is skipped when the predicate mentions `.` or `->` (whole-object init/assign/cast still checks), and `refined` whose base type is itself a pointer is not fully supported - the meta type shares the `ref` slot with the pointee; refine the pointee instead. Implicit conversion from an unrefined pointer to a refined pointer type warns; use an explicit `cast()`.

```rfc
refined int Pos where (this > 0);
refined Range ValidRange where (this.lo <= this.hi);

Pos n = 3;
ref(n);                    // fat assign-ref { ptr, on_assign }
__has_member(T, field)     // compile-time 0/1
__implements(T, Spec)      // field names + compatible types
```

Identity is a meta `Sym` on `type.ref` (no VT bit — `VT_STRUCT_MASK` occupies those bits). Field-store recheck applies to stack objects when the predicate does not mention `.` / `->`. Tests: `089`, `090`.

Non-goals: SMT, `forall`, refinement polymorphism, ABI changes.

---

## 6. Architecture

Single-pass, no IR/AST dump:

```
.dmm → tccpp.c (next) → tccgen.c (decl/block/unary/postfix)
     → targets/*/ *-gen.c → tccpe.c / tccelf.c
```

| Area | Files |
|------|--------|
| Lexer / kebab / strings | `tccpp.c` |
| Keywords | `tcctok.h` |
| Dialect flag | `libtcc.c` |
| Parser | `tccgen.c` |
| PE undeclared | `tccelf.c`, `tccpe.c` |
| CLI | `tcc.c` |
| Imports | `import/core/stdc/*.dmm` |

`vtop` is the operand stack (`SValue`: type, register, constant/local). Backends: `targets/x86_64`, `i386`, `arm`, `arm64`.

### Adding a keyword

1. `DEF(TOK_FOO, "foo")` in `tcctok.h`.
2. Handle in `block()`, `parse_btype()`, or `unary()` in `tccgen.c`.
3. Gate on `is_d_lang_current(tcc_state)`. Demote in C mode if needed (`tccpp.c`).

Slice lexer: `parse_num` must not swallow `..` (`0..3`). Anonymous slice structs use `(anon_sym++) | SYM_STRUCT`, never token 0.

---

## 7. Tests

```
python scripts/run_ported_tests.py
# 104 passed (000–106; skip 059/064/066/067 examples)
```

| Tests | Area |
|-------|------|
| `000`–`048` | Core C-like |
| `049`–`057` | alias, array, asm, atomics, cast, export, undeclared, matrix |
| `058`, `060`–`063` | fnptr, semicolons, defer, slices, inline |
| `065`, `068`–`075` | asmalias, float, anon struct, variadic, arena, assert, strings, kebab, lambda |
| `076`–`080` | `=>` / enum switch / shared, literate, trace, leaks, nullable |
| `081`–`088` | fnptr interface, methods, operators, nested, move |
| `089`–`090` | refined, assign-ref (`.rfc`) |
| `091`–`093` | colon UFCS, class/`::`, builtins |
| `094`–`099` | `version`, `static if`, move warnings, refine failure/array, no-check switch |
| `100`–`101` | struct invariants (pass/fail) |
| `102`–`104` | function contracts (pass/fail in/out) |
| `105`–`106` | refined types in structs, arrays, slices, pointers |
