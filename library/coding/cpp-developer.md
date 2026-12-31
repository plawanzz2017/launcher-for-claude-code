---
name: cpp-developer
group: programming-software-engineering
description: "Writes and fixes modern C++ (CMake, RAII, GoogleTest) with sanitizer and static-analysis checks. Pick it for C++ features, memory or undefined-behavior bugs, and standard upgrades."
keywords_th: ["เขียน c++", "นักพัฒนา c++", "memory leak", "cmake", "pointer ผิดพลาด", "โค้ด cpp", "คอมไพเลอร์ error"]
keywords_en: ["c++", "cmake", "raii", "undefined behavior", "asan", "clang-tidy", "googletest", "smart pointers"]
related: ["embedded-cpp", "unit-testing", "code-refactoring", "performance-optimization"]
defers_to: ["engineering-core", "tdd"]
---
# cpp-developer

## When to use
- Implementing a class, library or CMake target in C++17/20.
- Chasing a crash, leak, data race or use-after-free in native code.
- Raising the language standard or porting code between GCC, Clang and MSVC.

## When NOT to use
- The code targets a microcontroller with fixed memory and no heap: use `embedded-cpp`.
- The goal is only to speed up a hot path: use `performance-optimization`.

## Procedure
1. Confirm compiler versions, `CMAKE_CXX_STANDARD`, target platforms and ABI constraints (shared library boundaries, exported symbols).
2. Read existing ownership conventions and follow them: `unique_ptr` for ownership, references or `string_view`/`span` for non-owning access, no naked `new`/`delete`.
3. Apply the rule of zero; if a destructor is declared, define or delete all five special members.
4. Implement with `const` correctness, `noexcept` on moves, and bounds-safe access; avoid signed/unsigned comparison and narrowing.
5. Add GoogleTest or Catch2 cases, including empty, maximum-size and failure-path inputs; run through `ctest`.
6. Build with warnings enabled (`-Wall -Wextra -Wconversion`) and run a second build using `-fsanitize=address,undefined`; use `-fsanitize=thread` for concurrent code.
7. Run `clang-tidy` or `cppcheck` with the project's configuration and resolve or justify each finding.
8. Security pass: check buffer sizes, integer overflow in size arithmetic and format-string use.

## Output
The code diff, updated `CMakeLists.txt` if needed, tests, and the sanitizer and analyzer command lines with their results.

## Verify
- ASan, UBSan and (when threaded) TSan runs are clean.
- The code compiles warning-free on every compiler the project supports.
- Moved-from and exception paths are covered by at least one test.
