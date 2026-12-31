---
name: embedded-cpp
group: robotics-iot-embedded-systems
description: "Write C++ for resource-constrained targets: no heap after init, no exceptions or RTTI, constexpr, templates for register access. Pick it for structuring firmware in modern C++ with size and safety rules."
keywords_th: ["C++ สำหรับระบบฝังตัว", "เขียน C++ บนไมโครคอนโทรลเลอร์", "ลดขนาดเฟิร์มแวร์", "static allocation", "MISRA C++", "คลาสสำหรับ driver", "constexpr", "ไม่ใช้ heap"]
keywords_en: ["embedded C++", "-fno-exceptions", "-fno-rtti", "MISRA C++", "static allocation", "constexpr register", "arm-none-eabi-size", "CRTP HAL"]
related: ["cpp-developer", "microcontroller-programming", "design-patterns", "unit-testing"]
defers_to: ["engineering-core"]
---
# embedded-cpp

## When to use
- Designing a hardware abstraction layer or peripheral drivers as C++ classes and templates.
- Shrinking flash/RAM use or removing dynamic allocation from an existing firmware codebase.
- Preparing firmware code to meet a coding standard such as MISRA C++ or C++ Core Guidelines.

## When NOT to use
- Desktop or server C++ belongs in `cpp-developer`; chip bring-up and register timing belong in `microcontroller-programming`.
- Host-side test authoring belongs in `unit-testing`.

## Procedure
1. Confirm the toolchain, C++ standard (for example C++17), target core and which coding standard the project must follow; do not assume one.
2. Set flags: -fno-exceptions, -fno-rtti, -ffunction-sections, -fdata-sections with --gc-sections, plus -Wall -Wextra -Wconversion.
3. Ban heap use after initialisation: use std::array, fixed-capacity containers, placement into static storage, or pool allocators; override or trap operator new.
4. Wrap memory-mapped registers in volatile-correct types; use constexpr and templates (or CRTP) so pin and peripheral choices resolve at compile time with zero overhead.
5. Use static_assert to check sizes, alignment and configuration constants.
6. Keep ISR-shared data in std::atomic or guarded sections; avoid virtual calls inside ISRs.
7. Inspect results: arm-none-eabi-size and nm --size-sort (or the equivalent for the target) to find the largest symbols; compare before and after.
8. Run logic on the host with fakes for the hardware layer.

## Output
Headers and sources with the abstraction layer, the build flag set, a size report (text/data/bss) before and after, and a list of deviations from the chosen coding standard.

## Verify
- Linking with allocation functions trapped shows no runtime heap calls.
- Size report matches the flash and RAM budget.
- Host tests pass and the build is warning-free at the chosen warning level.
