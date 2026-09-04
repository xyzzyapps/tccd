import os
import re

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c_tests_dir = os.path.join(_ROOT, "tests", "tests2")
d_tests_dir = os.path.join(_ROOT, "test-d")

# The core 48 standard program test cases to port
core_tests = [
    "00_assignment", "01_comment", "02_printf", "04_for", "05_array", "06_case",
    "07_function", "08_while", "09_do_while", "10_pointer", "11_precedence",
    "12_hashdefine", "13_integer_literals", "14_if", "15_recursion", "16_nesting",
    "17_enum", "19_pointer_arithmetic", "20_pointer_comparison", "21_char_array",
    "22_floating_point", "23_type_coercion", "24_math_library", "25_quicksort",
    "26_character_constants", "28_strings", "29_array_address", "30_hanoi",
    "31_args", "33_ternary_op", "34_array_assignment", "37_sprintf",
    "38_multiple_array_index", "40_stdio", "43_void_param", "44_scoped_declarations",
    "45_empty_for", "47_switch_return", "48_nested_break", "49_bracket_evaluation",
    "50_logical_second_arg", "51_static", "52_unnamed_enum", "54_goto",
    "55_lshift_type", "61_integers", "70_floating_point_literals", "72_long_long_constant"
]

def translate_content(name, content):
    mod_name = name
    if name[0].isdigit():
        mod_name = "t" + name
    translated = f"module test_d.{mod_name};\n\n"
    
    # Track which modules to import
    imports = set()
    
    # Handle C library headers and standard printf declarations
    if "printf" in content or "sprintf" in content:
        imports.add("core.stdc.stdio")
    if "sin" in content or "cos" in content or "sqrt" in content or "fabs" in content or "pow" in content:
        imports.add("core.stdc.math")
    if "exit" in content or "atoi" in content or "qsort" in content:
        imports.add("core.stdc.stdlib")

    for imp in sorted(imports):
        translated += f"import {imp};\n"
    if imports:
        translated += "\n"

    # Remove C standard includes & redundant printf declarations
    content = re.sub(r'#include\s+<[^>]+>', '', content)
    content = re.sub(r'#include\s+"[^"]+"', '', content)
    content = re.sub(r'extern\s+int\s+printf\s*\([^)]*\)\s*;', '', content)
    content = re.sub(r'int\s+printf\s*\([^)]*\)\s*;', '', content)
    content = re.sub(r'int\s+sprintf\s*\([^)]*\)\s*;', '', content)

    # Convert C-style typedef to D-style alias
    # e.g., typedef int MyInt; -> alias MyInt = int;
    # e.g., typedef struct FunStruct MyFunStruct; -> alias MyFunStruct = struct FunStruct;
    def repl_typedef(m):
        base_type = m.group(1).strip()
        new_type = m.group(2).strip()
        return f"alias {new_type} = {base_type};"
    content = re.sub(r'typedef\s+([^;]+)\s+(\w+)\s*;', repl_typedef, content)

    # Convert #define macro constants to D-style const
    # e.g., #define FRED 12 -> const int FRED = 12;
    content = re.sub(r'#define\s+(\w+)\s+(\d+)', r'const int \1 = \2;', content)
    # e.g., #define FRED 12.0 -> const double FRED = 12.0;
    content = re.sub(r'#define\s+(\w+)\s+(\d+\.\d+)', r'const double \1 = \2;', content)
    # Handle function-like macros for 12_hashdefine
    content = re.sub(r'#define\s+BLOGGS\(x\)\s+\(12\*\(x\)\)', 'int BLOGGS(int x) { return 12 * x; }', content)

    # Convert C-style multidimensional static arrays to D-style
    # e.g., int Array[10][20]; -> int[10][20] Array;
    content = re.sub(r'\b(int|double|char|float|void\*)\s+(\w+)\[(\d+)\]\[(\d+)\]', r'\1[\3][\4] \2', content)
    # e.g., int Array[10]; -> int[10] Array;
    content = re.sub(r'\b(int|double|char|float|void\*)\s+(\w+)\[(\d+)\]', r'\1[\3] \2', content)
    # e.g., struct fred jones[2]; -> struct fred[2] jones;
    content = re.sub(r'\bstruct\s+(\w+)\s+(\w+)\[(\d+)\]', r'struct \1[\3] \2', content)

    # Convert C-style casts to D-style cast
    # e.g., (int)expr -> cast(int)expr
    content = re.sub(r'\((int|double|char|float|void\*)\)', r'cast(\1)', content)
    content = re.sub(r'\(void\s*\(\*\)\(void\)\)', r'cast(void function())', content)

    # Clean up standard C comments & layout
    translated += content.strip() + "\n"
    return translated

os.makedirs(d_tests_dir, exist_ok=True)

for test in core_tests:
    c_path = os.path.join(c_tests_dir, test + ".c")
    d_path = os.path.join(d_tests_dir, test + ".dmm")
    
    if os.path.exists(c_path):
        with open(c_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        translated = translate_content(test, content)
        
        with open(d_path, "w", encoding="utf-8") as f:
            f.write(translated)
        print(f"Successfully ported: {test} -> {d_path}")
    else:
        print(f"Warning: C test file not found: {c_path}")
