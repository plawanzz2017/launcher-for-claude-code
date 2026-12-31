---
name: arduino-development
group: robotics-iot-embedded-systems
description: "Build Arduino sketches and libraries for Uno, Nano, Mega and compatible boards: pins, timers, serial, non-blocking loops. Pick it for hobby-to-prototype projects using the Arduino framework."
keywords_th: ["เขียนโค้ด Arduino", "อาดุยโน่", "สเก็ตช์ Arduino", "บอร์ด Uno", "ควบคุมเซอร์โว", "อ่านค่าเซนเซอร์ Arduino", "ไลบรารี Arduino", "Serial Monitor"]
keywords_en: ["Arduino sketch", "Uno Nano Mega", "millis non-blocking", "Servo library", "PROGMEM F() macro", "arduino-cli", "SRAM shortage", "serial debug"]
related: ["microcontroller-programming", "sensor-integration", "motor-control", "esp32-development"]
defers_to: ["engineering-core"]
---
# arduino-development

## When to use
- Writing a sketch that reads sensors and drives LEDs, relays, servos or displays on an Uno, Nano or Mega.
- Replacing blocking delay() code with a non-blocking state machine.
- Diagnosing random resets, garbled Serial output or running out of SRAM on an ATmega328P board.

## When NOT to use
- Register-level or non-Arduino chip work belongs in `microcontroller-programming`; ESP32 boards using Wi-Fi/BLE belong in `esp32-development`.
- Closed-loop speed or position tuning belongs in `pid-control`.

## Procedure
1. Confirm the board, its logic voltage (5 V or 3.3 V), and the datasheet current limits per pin and in total; never drive motors or relay coils directly from a pin.
2. Build a pin map table and check for conflicts: Servo disables PWM on pins 9/10 on Uno, tone() uses a timer that affects pins 3/11.
3. Replace delay() with millis() timing using unsigned subtraction (now - last >= interval) so the roughly 49.7-day rollover is safe.
4. Save SRAM: put strings in flash with F(), avoid String concatenation in loops, check compile output for global variable usage.
5. Debounce inputs (about 5-20 ms in software) and use INPUT_PULLUP to avoid floating pins.
6. Keep ISRs minimal; mark shared variables volatile.
7. Add a watchdog or a serial-timeout failsafe that sets outputs to a safe state.
8. Compile with warnings on (arduino-cli or IDE verbose) and test with actuators unpowered first, then powered from a separate supply with common ground.

## Output
A compilable sketch (plus any library files), a wiring and pin table, and a test checklist with expected Serial output.

## Verify
- Compile report shows SRAM usage with comfortable headroom.
- A 24-hour or simulated millis() rollover run shows no timing glitch.
- Disconnecting the input or serial link leaves outputs in the safe state.
