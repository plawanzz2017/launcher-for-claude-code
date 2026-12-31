---
name: microcontroller-programming
group: robotics-iot-embedded-systems
description: "Write and debug bare-metal or RTOS microcontroller firmware: clocks, GPIO, timers, ADC, UART, interrupts, watchdog. Pick it for chip-level bring-up and timing work on STM32, AVR, RP2040 or nRF."
keywords_th: ["เขียนโปรแกรมไมโครคอนโทรลเลอร์", "ไมโครคอนโทรลเลอร์", "เฟิร์มแวร์", "อินเทอร์รัพต์", "ตั้งค่า timer", "วอทช์ด็อก", "บอร์ด STM32", "โปรแกรมฝังตัว"]
keywords_en: ["firmware", "bare-metal", "interrupt handler", "timer PWM registers", "watchdog reset", "datasheet bring-up", "linker map", "RTOS task"]
related: ["embedded-cpp", "arduino-development", "esp32-development", "hardware-debugging"]
defers_to: ["engineering-core"]
---
# microcontroller-programming

## When to use
- Bringing up a new MCU board (STM32, AVR, RP2040, nRF) from its datasheet: clock tree, pin-mux, GPIO, timers.
- Writing interrupt-driven firmware that uses ADC, UART, SPI or PWM peripherals.
- Fixing watchdog resets, stack overflow, or missed deadlines on a bare-metal or RTOS target.

## When NOT to use
- Arduino-framework sketches belong in `arduino-development`; Wi-Fi/BLE work on ESP-IDF belongs in `esp32-development`.
- Class and template design for firmware belongs in `embedded-cpp`; probing a misbehaving board belongs in `hardware-debugging`.

## Procedure
1. Confirm the exact part number, supply voltage, clock source, flash/RAM size and pin-mux from the datasheet and errata; list anything unconfirmed.
2. Check electrical limits: per-pin source/sink current, total package current, 3.3 V vs 5 V level shifting, brown-out threshold.
3. Compute peripheral settings: f_PWM = f_clk / ((PSC+1)(ARR+1)); UART divisor with baud error kept under about 2%.
4. Keep ISRs short (set a flag or push to a ring buffer), declare shared variables volatile, and protect multi-byte reads from torn access.
5. Size stack and static RAM from the linker map file, including worst-case ISR nesting.
6. Enable watchdog and brown-out reset; define the safe output state at reset (pull resistors, outputs inactive).
7. Provide an emergency-stop path that cuts actuator power independent of firmware.
8. Test on the bench with a current-limited supply; measure latency and jitter with a logic analyzer or oscilloscope.

## Output
Firmware source files, a pin and peripheral table, a timing budget, a RAM/flash summary from the map file, and a bench test log.

## Verify
- Measured PWM frequency and baud rate match the computed values.
- Map file shows free RAM margin after worst-case stack depth.
- Pulling power and forcing a watchdog reset leaves every output in its safe state.
