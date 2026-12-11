import os
import subprocess
import re
import shutil
import tempfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
expect_dir = os.path.join(_ROOT, "test-d", "expect")
d_tests_dir = os.path.join(_ROOT, "test-d")

def _find_dmm():
    names = ["dmm.exe", "dmm"]
    dirs = [
        os.path.join(_ROOT, "build", "Release"),
        os.path.join(_ROOT, "build"),
        _ROOT,
    ]
    for d in dirs:
        for name in names:
            p = os.path.join(d, name)
            if os.path.isfile(p):
                return p
    return os.path.join(_ROOT, "build", "Release", "dmm.exe")

tcc_exe = os.environ.get("DMM") or _find_dmm()

if not os.path.isfile(tcc_exe):
    raise SystemExit(
        f"dmm executable not found at {tcc_exe}; build it first: "
        "cmake --build build --config Release"
    )

# Run tests in an isolated scratch directory: some tests write files
# (078 writes trace.yaml, 033 writes test-d/expect/fred.txt) and must not
# dirty the source tree. DMMROOT lets the compiler locate import/.
tcc_cwd = tempfile.mkdtemp(prefix="dmm-tests-")
os.makedirs(os.path.join(tcc_cwd, "test-d", "expect"), exist_ok=True)
test_env = dict(os.environ, DMMROOT=_ROOT)

core_tests = [
    "000_assignment",
    "001_comment",
    "002_printf",
    "003_for",
    "004_array",
    "005_case",
    "006_function",
    "007_while",
    "008_do_while",
    "009_pointer",
    "010_precedence",
    "011_hashdefine",
    "012_integer_literals",
    "013_if",
    "014_recursion",
    "015_nesting",
    "016_enum",
    "017_pointer_arithmetic",
    "018_pointer_comparison",
    "019_char_array",
    "020_floating_point",
    "021_type_coercion",
    "022_math_library",
    "023_quicksort",
    "024_character_constants",
    "025_strings",
    "026_array_address",
    "027_hanoi",
    "028_args",
    "029_ternary_op",
    "030_array_assignment",
    "031_sprintf",
    "032_multiple_array_index",
    "033_stdio",
    "034_void_param",
    "035_scoped_declarations",
    "036_empty_for",
    "037_switch_return",
    "038_nested_break",
    "039_bracket_evaluation",
    "040_logical_second_arg",
    "041_static",
    "042_unnamed_enum",
    "043_goto",
    "044_lshift_type",
    "045_integers",
    "046_floating_point_literals",
    "047_long_long_constant",
    "048_hello",
    "049_test_alias",
    "050_test_array",
    "051_test_asm",
    "052_test_atomics",
    "053_test_cast",
    "054_test_cast_compound",
    "055_test_dllexport",
    "056_test_dynamic_undeclared",
    "057_test_matrix",
    "058_test_function_ptr",
    "060_test_semicolons",
    "061_test_defer",
    "062_test_slices",
    "063_test_inline",
    "065_test_asmalias",
    "068_test_float_special",
    "069_test_anonymous_struct_union",
    "070_test_variadic",
    "071_test_arena_allocator",
    "072_test_assert",
    "073_test_raw_strings",
    "074_test_heredocs",
    "075_test_lambda",
    "075_test_kebab_case",
    "076_modern_betterc",
    "077_literate_betterc",
    "078_runtime_tracing",
    "079_leak_detector",
    "080_nullable_types",
    "081_test_struct_fnptr_interface",
    "082_test_btick_method",
    "083_test_btick_ops",
    "084_test_btick_vector_plus",
    "085_interaction_tests",
    "086_test_nested_functions",
    "087_test_move",
    "088_test_methods_and_vector",
    "089_test_refined_types",
    "090_test_assign_ref",
    "091_test_colon_method",
    "092_test_class_scope",
    "093_test_builtins",
    "094_test_version",
    "095_test_static_if",
    "096_test_move_warnings",
    "097_test_refine_fail",
    "098_test_refine_array",
    "099_no_refine_check",
    "100_test_invariants",
    "101_test_invariant_fail",
    "102_test_contracts",
    "103_test_contract_fail",
    "104_test_contract_in_fail",
    "105_test_refine_containers",
    "106_test_refine_struct_fail",
]



passed_tests = []
failed_tests = []

def normalize_output(text):
    # Normalize Windows/Unix newlines and remove trailing whitespace
    text = text.replace('\r\n', '\n')
    lines = [line.rstrip() for line in text.split('\n')]
    # Filter out compiler warnings from expected output
    lines = [line for line in lines if "warning:" not in line]
    while lines and lines[-1] == '':
        lines.pop()
    return '\n'.join(lines)

for test in core_tests:
    d_file = os.path.join(d_tests_dir, test + ".rfc")
    if not os.path.exists(d_file):
        d_file = os.path.join(d_tests_dir, test + ".dmm")
    if not os.path.exists(d_file):
        d_file = os.path.join(d_tests_dir, test + ".dmm.md")
    if not os.path.exists(d_file):
        d_file = os.path.join(d_tests_dir, test + ".md")
    if not os.path.exists(d_file):
        d_file = os.path.join(d_tests_dir, test + ".rfc.md")
    expect_file = os.path.join(expect_dir, test + ".expect")
    
    if not os.path.exists(d_file):
        print(f"[-] {test}: Missing test source file")
        failed_tests.append((test, "Missing test source file"))
        continue
    
    if not os.path.exists(expect_file):
        print(f"[-] {test}: Missing .expect file")
        failed_tests.append((test, "Missing .expect file"))
        continue
        
    with open(expect_file, "r", encoding="utf-8-sig") as f:
        expected = normalize_output(f.read())
        
    # Execute the test in-memory
    if test == "078_runtime_tracing":
        cmd = [tcc_exe, "-trace", "run", d_file]
    elif test == "079_leak_detector":
        cmd = [tcc_exe, "-check-leaks", "run", d_file]
    elif test == "099_no_refine_check":
        cmd = [tcc_exe, "-no-refine-check", "run", d_file]
    else:
        cmd = [tcc_exe, "run", d_file]
    
    # 31_args needs special arguments
    if test == "028_args":
        cmd += ["arg1", "arg2", "arg3", "arg4", "arg5"]
        
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=5,
                             cwd=tcc_cwd, env=test_env)
        stdout = normalize_output(res.stdout)
        stderr = res.stderr.strip()

        # Optional <test>.expect-exit: expected process exit code (default 0)
        exit_file = os.path.join(expect_dir, test + ".expect-exit")
        expected_exit = 0
        if os.path.exists(exit_file):
            with open(exit_file, "r", encoding="utf-8-sig") as f:
                expected_exit = int(f.read().strip())

        # Optional <test>.expect-stderr-contains: substrings required in stderr
        contains_file = os.path.join(expect_dir, test + ".expect-stderr-contains")
        required_stderr = []
        if os.path.exists(contains_file):
            with open(contains_file, "r", encoding="utf-8-sig") as f:
                required_stderr = [line.strip() for line in f if line.strip()]
        missing_stderr = [r for r in required_stderr if r not in res.stderr]

        # Optional <test>.expect-warnings: compare warning messages only
        warn_expect_file = os.path.join(expect_dir, test + ".expect-warnings")
        expected_warnings = None
        if os.path.exists(warn_expect_file):
            with open(warn_expect_file, "r", encoding="utf-8-sig") as f:
                expected_warnings = [line.strip() for line in f if line.strip()]
        actual_warnings = []
        for line in res.stderr.splitlines():
            i = line.find("warning:")
            if i >= 0:
                actual_warnings.append(line[i + len("warning:"):].strip())

        if res.returncode != expected_exit:
            print(f"[-] {test}: Compile/Run failed with code {res.returncode} (expected {expected_exit})")
            print(f"    Stderr: {stderr}")
            failed_tests.append((test, f"Compile/Run failed: {stderr}"))
        elif stdout != expected:
            print(f"[-] {test}: Output Mismatch")
            print("--- Expected ---")
            print(expected)
            print("--- Actual ---")
            print(stdout)
            failed_tests.append((test, "Output mismatch"))
        elif missing_stderr:
            print(f"[-] {test}: Stderr is missing expected text {missing_stderr}")
            print(f"    Stderr: {stderr}")
            failed_tests.append((test, "Stderr text missing"))
        elif expected_warnings is not None and actual_warnings != expected_warnings:
            print(f"[-] {test}: Warning Mismatch")
            print(f"--- Expected warnings ---\n{expected_warnings}")
            print(f"--- Actual warnings ---\n{actual_warnings}")
            failed_tests.append((test, "Warning mismatch"))
        else:
            print(f"[+] {test}: PASSED")
            passed_tests.append(test)
    except subprocess.TimeoutExpired:
        print(f"[-] {test}: Execution Timeout")
        failed_tests.append((test, "Execution timeout"))
    except Exception as e:
        print(f"[-] {test}: Error running test: {e}")
        failed_tests.append((test, str(e)))

print("\n==============================")
print(f"TOTAL: {len(core_tests)} | PASSED: {len(passed_tests)} | FAILED: {len(failed_tests)}")
print("==============================")
if failed_tests:
    print("Failed Tests:")
    for test, err in failed_tests:
        print(f" - {test}: {err}")
else:
    print("All tests verified successfully!")

shutil.rmtree(tcc_cwd, ignore_errors=True)
