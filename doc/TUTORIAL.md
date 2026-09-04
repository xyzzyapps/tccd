# Learn D BetterC in Y Minutes

D is a modern, general-purpose systems programming language. The **BetterC** subset of D disables the garbage collector, RTTI, and class-based OOP so programs link with ordinary C libraries.

`dmm` compiles this dialect from **`.dmm`** (and **`.rfc`**) files. Every example below is a complete program; copy it and run `dmm run file.dmm`.

See [SPEC.md](SPEC.md) for the language spec.

---

## Table of Contents

1. [Lexical syntax & comments](#1-lexical-syntax--comments)
2. [Modules and imports](#2-modules-and-imports)
3. [Types](#3-types)
4. [Casts](#4-casts)
5. [Arrays and slices](#5-arrays-and-slices)
6. [Assert and enum switch](#6-assert-and-enum-switch)
7. [Raw strings and heredocs](#7-raw-strings-and-heredocs)
8. [`asmalias`, `export`, `=>`](#8-asmalias-export-)
9. [Undeclared dynamic symbols](#9-undeclared-dynamic-symbols)
10. [Methods, `class`, and colon calls](#10-methods-class-and-colon-calls)
11. [`defer`](#11-defer)
12. [Nullable types](#12-nullable-types)
13. [Nested functions](#13-nested-functions)
14. [Linear `move`](#14-linear-move)
15. [Lambdas](#15-lambdas)
16. [Refined types](#16-refined-types)
17. [Showcase](#17-showcase)
18. [CLI](#18-cli)

---

## 1. Lexical syntax & comments

`//`, `/* */`, and nested `/+ +/` comments.

```d
import core.stdc.stdio;

int main() {
    // Single-line comment
    /*
       C-style block comment.
    */
    /+
       Nested block comment.
       /+ inner +/
    +/
    printf("ok\n");
    return 0;
}
```

---

## 2. Modules and imports

No `#` preprocessor in `.dmm` files. `import pkg.name;` loads `import/pkg/name.dmm` once. `module name;` is accepted and ignored.

```d
module my.custom.app;

import core.stdc.stdio;
import core.stdc.string;
import core.stdc.math;

int main() {
    printf("hello\n");
    return 0;
}
```

---

## 3. Types

- Arrays: `T[N] name;` (not `T name[N];`).
- `pointer` is `void*`. `string` is `const char*`. `null` is the null pointer.
- `auto x = e` infers the type from the initializer.
- Kebab-case: `a-b` is `a_b`; `-foo` is `_foo`. Subtraction still needs spaces: `a - b`.

```d
import core.stdc.stdio;

int main() {
    bool ok = true;
    bool no = false;
    string s = "hello";
    int n = 7;
    auto m = n;
    pointer z = null;
    int[5] arr;
    arr[0] = 10;
    int a-b = 10;
    int -foo = 20;
    printf("bool=%d %d\n", ok, no);
    printf("string=%s auto=%d isnull=%d kebab=%d\n", s, m, z == null, a-b + -foo);
    return 0;
}
```

Trailing `;` after `struct` / `class` / `enum` is optional.

```d
import core.stdc.stdio;

struct Point {
    int x;
    int y;
}

int main() {
    Point p;
    p.x = 1;
    p.y = 2;
    printf("%d %d\n", p.x, p.y);
    return 0;
}
```

---

## 4. Casts

Use `cast(T) expr`. C-style `(T) expr` is an error. Compound literals: `cast(struct Point){10, 20}`.

```d
import core.stdc.stdio;

struct Point {
    int x;
    int y;
};

int main() {
    bool active = true;
    int rounded = cast(int)3.14159;
    struct Point p = cast(struct Point){10, 20};
    printf("active=%d rounded=%d x=%d y=%d\n", active, rounded, p.x, p.y);
    return 0;
}
```

---

## 5. Arrays and slices

A slice `T[]` is `{ length, ptr }`. Slice with `arr[start..end]`. Bounds checks are on by default.

`shared T*` is a mutable borrow; `T*` is read-only. Two `shared` pointers to the same local warn.

```d
import core.stdc.stdio;

int main() {
    int[5] arr;
    int i;
    for (i = 0; i < 5; i++) {
        arr[i] = i * 10;
    }
    int[] slice = arr[0..3];
    printf("slice.length = %d\n", slice.length);
    printf("slice[0] = %d\n", slice[0]);

    int val = 42;
    int* p1 = &val;
    int* p2 = &val;
    printf("p1: %d, p2: %d\n", *p1, *p2);
    return 0;
}
```

---

## 6. Assert and enum switch

`assert(cond)` and `assert(cond, "msg")`. Switch on an enum without every `case` (and without `default`) warns.

```d
import core.stdc.stdio;

enum Color {
    Red,
    Green,
    Blue
}

int square(int x) => x * x;

void test_enum_exhaustiveness(enum Color c) {
    switch(c) {
        case Red:
            printf("Red\n");
            break;
        case Green:
            printf("Green\n");
            break;
        // Blue missing: exhaustiveness warning
    }
}

int main() {
    assert(1 == 1);
    printf("Square of 5: %d\n", square(5));
    test_enum_exhaustiveness(Red);
    return 0;
}
```

---

## 7. Raw strings and heredocs

`r"..."` keeps backslashes. `q{...}`, `q"..."`, `q|...|` are heredocs.

```d
import core.stdc.stdio;

int main() {
    string path = r"path\to\file";
    string doc = q{
        Line 1
        Line 2
    };
    printf("path=%s\n", path);
    printf("doc=%s\n", doc);
    return 0;
}
```

---

## 8. `asmalias`, `export`, `=>`

```d
import core.stdc.stdio;

int add(int a, int b) {
    return a + b;
}

asmalias sum = add;

int square(int x) => x * x;

export void process_data() {
    printf("exported\n");
}

int main() {
    printf("sum=%d square=%d\n", sum(10, 20), square(5));
    process_data();
    return 0;
}
```

---

## 9. Undeclared dynamic symbols

On Windows, undeclared calls resolve from system DLLs. Default return type is `int`; use `cast(T)` to coerce.

```d
import core.stdc.stdio;

int main() {
    uint t = GetTickCount();
    printf(cast(const char*)"tick non-zero: %d\n", t > 0);
    return 0;
}
```

---

## 10. Methods, `class`, and colon calls

Methods mangle to `Struct_name(Struct *this, ...)`. Inside the body use `this->field`.

- `obj.method(args)` / `ptr->method(args)` inject `this`.
- `obj:method(args)` does the same for mangled methods.
- Function-pointer fields: `s:push(10)` is `s.push(&s, 10)` when the first parameter is a pointer.
- `class` is `struct`. Out-of-line: `Ret Class::name(Args) { ... }`.
- Operators: `operator_plus` and `` a `+ b ``.

```d
import core.stdc.stdio;

class Point {
    int x;
    int y;
    int sum();
    void move_by(int dx, int dy);
};

int Point::sum() {
    return this->x + this->y;
}

void Point::move_by(int dx, int dy) {
    this->x += dx;
    this->y += dy;
}

int main() {
    Point p;
    p.x = 1;
    p.y = 2;
    printf("sum=%d\n", p:sum());
    p:move_by(3, 4);
    printf("xy=%d %d\n", p.x, p.y);
    return 0;
}
```

Inline methods and colon UFCS on `fnptr` fields:

```d
import core.stdc.stdio;

struct Rectangle {
    int width;
    int height;
    int area() {
        return this->width * this->height;
    }
    void scale(int factor) {
        this->width *= factor;
        this->height *= factor;
    }
};

int main() {
    Rectangle r;
    r.width = 4;
    r.height = 5;
    r:scale(2);
    printf("Area: %d\n", r:area());
    return 0;
}
```

```d
import core.stdc.stdio;

struct Stack {
    int[8] data;
    int count;
    void fnptr(struct Stack *, int) push;
    int fnptr(struct Stack *) pop;
};

void stack_push(struct Stack *s, int v) {
    s->data[s->count] = v;
    s->count = s->count + 1;
}

int stack_pop(struct Stack *s) {
    s->count = s->count - 1;
    return s->data[s->count];
}

void stack_init(struct Stack *s) {
    s->count = 0;
    s->push = &stack_push;
    s->pop = &stack_pop;
}

int main() {
    struct Stack s;
    stack_init(&s);
    s:push(10);
    s:push(20);
    printf("pop=%d\n", s:pop());
    printf("pop=%d\n", s:pop());
    return 0;
}
```

~~~~d
import core.stdc.stdio;

struct Vector {
    int x;
    int y;
    Vector operator_plus(Vector other) {
        Vector res;
        res.x = this->x + other.x;
        res.y = this->y + other.y;
        return res;
    }
};

int main() {
    Vector v1;
    v1.x = 1;
    v1.y = 2;
    Vector v2;
    v2.x = 10;
    v2.y = 20;
    Vector v3 = v1 `+ v2;
    printf("v3=%d %d\n", v3.x, v3.y);
    return 0;
}
~~~~

---

## 11. `defer`

Runs at the end of the enclosing block (including `return` / `break`).

```d
import core.stdc.stdio;

int main() {
    defer printf("defer 1 (outermost)\n");
    {
        defer printf("defer 2 (inner block)\n");
        printf("body inside inner block\n");
    }
    printf("body of outermost\n");
    return 0;
}
```

---

## 12. Nullable types

`T?`, compare with `null`, unwrap with `.value` or postfix `!`.

```d
import core.stdc.stdio;

int main() {
    int? x = null;
    int? y = 42;
    if (x == null) {
        printf("x is null\n");
    }
    if (y != null) {
        printf("y is not null: %d\n", y.value);
    }
    y = 50;
    printf("unwrap y: %d\n", y!);
    return 0;
}
```

---

## 13. Nested functions

Locals declared **before** the nested function are captured. Recursion works.

```d
import core.stdc.stdio;

int sum_to(int n) {
    int acc = 0;
    void add(int k) {
        if (k > 0) {
            acc = acc + k;
            add(k - 1);
        }
    }
    add(n);
    return acc;
}

int main() {
    printf("%d\n", sum_to(5));
    return 0;
}
```

---

## 14. Linear `move`

`move T*` is unique ownership. Unary `move` transfers and zeros the source. No automatic free.

```d
import core.stdc.stdio;
import core.stdc.stdlib;

int main() {
    move int* p = cast(move int*)malloc(sizeof(int));
    *p = 42;
    move int* q = move p;
    printf("q=%d p_is_null=%d\n", *q, p == null);
    free(q);
    return 0;
}
```

---

## 15. Lambdas

Parameters must be typed. Capture follows nested-function rules.

```d
import core.stdc.stdio;

int main() {
    auto f = lambda (int x) => x * 2;
    auto g = lambda (int x, int y) => x + y;
    assert(f(2) == 4);
    assert(g(2, 3) == 5);
    int outer = 10;
    auto k = lambda (int y) => outer + y;
    assert(k(5) == 15);
    printf("lambda tests passed\n");
    return 0;
}
```

---

## 16. Refined types

Save as **`.rfc`**. Predicates are checked at runtime; ABI is the base type.

```d
import core.stdc.stdio;

refined int Pos where (this > 0);

int main() {
    Pos p = 3;
    printf("pos=%d\n", cast(int)p);
    p = 9;
    printf("pos2=%d\n", cast(int)p);
    return 0;
}
```

---

## 17. Showcase

Save as `tutorial.dmm` and run `dmm run tutorial.dmm`.

```d
module tutorial_showcase;

import core.stdc.stdio;
import core.stdc.math;

struct Point {
    int x;
    int y;
    int sum() {
        return this->x + this->y;
    }
};

int add(int a, int b) => a + b;
asmalias total = add;

int main() {
    Point p;
    p.x = 10;
    p.y = 20;
    printf("sum=%d\n", p:sum());
    printf("add=%d\n", total(25, 75));

    int[5] scores;
    int i;
    for (i = 0; i < 5; i++) {
        scores[i] = (i + 1) * 10;
    }
    int[] sl = scores[0..3];
    printf("slice.length=%d first=%d\n", sl.length, sl[0]);

    string raw = r"path\to\file";
    printf("raw=%s\n", raw);

    int? n = null;
    if (n == null) {
        printf("n is null\n");
    }
    n = 42;
    printf("n=%d\n", n.value);

    {
        defer printf("defer at block end\n");
        printf("inside block\n");
    }

    uint ticks = GetTickCount();
    printf(cast(const char*)"ticks_ok=%d\n", ticks > 0);

    int my-var = 50;
    printf("kebab=%d\n", my-var);
    return 0;
}
```

---

## 18. CLI

```powershell
cmake -B build
cmake --build build --config Release
build/Release/dmm.exe run tutorial.dmm
build/Release/dmm.exe build tutorial.dmm
```

```powershell
dmm -trace run app.dmm
dmm -check-leaks run app.dmm
dmm -json-errors build app.dmm
```
