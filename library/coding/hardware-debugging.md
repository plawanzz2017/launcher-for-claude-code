---
name: hardware-debugging
group: robotics-iot-embedded-systems
description: "Systematically debug embedded and robot hardware faults: power rails, buses, resets, noise and wiring using multimeter, scope and logic analyzer. Pick it when a board misbehaves."
keywords_th: ["ดีบักฮาร์ดแวร์", "บอร์ดรีเซ็ตเอง", "วัดไฟ", "I2C ไม่ตอบ", "ออสซิลโลสโคป", "ไฟตก brownout", "หาสาเหตุวงจรเสีย"]
keywords_en: ["brownout reset", "I2C pull-up", "logic analyzer", "oscilloscope probing", "SWD debug", "ground loop", "power rail ripple"]
related: ["electrical-schematic", "microcontroller-programming", "motor-control", "sensor-integration"]
defers_to: ["diagnose"]
---
# hardware-debugging

## When to use
- A board resets randomly, hangs, or works on USB but fails on battery or motor power.
- An I2C, SPI or UART peripheral does not respond or returns garbage.
- Sensors read noisy values only when motors or radios are active.

## When NOT to use
- Pure software bugs with no hardware symptom: `diagnose`.
- Designing a new circuit: `electrical-schematic`.

## Procedure
1. Write down the symptom, how often it happens, firmware version and what changed last. Power off before touching wiring.
2. Inspect visually: solder bridges, cold joints, connector seating, reversed polarity, wire gauge for motor current.
3. With a multimeter, check each rail unloaded and loaded against the datasheet tolerance, and continuity of ground between modules.
4. Scope the rail at the failing chip during the fault; look for dips from motor start or radio transmit (brownout) and ripple. Add bulk and decoupling capacitance or a separate supply if confirmed.
5. For buses, confirm voltage levels match, pull-ups are present (I2C) and clock speed suits the wire length; capture with a logic analyzer and decode address, ACK and timing.
6. Isolate: swap suspect board, cable or sensor, one variable at a time.
7. Use SWD or a JTAG probe to read the reset-cause register and fault handlers.
8. Re-test under the original failing load, not just on the bench.

## Output
Fault report: symptom, measurements with values, root cause, fix applied, and remaining risks.

## Verify
- The fault is reproduced before the fix and absent after under the same conditions.
- Rail measurements stay within datasheet limits during peak load.
- The fix survives a repeated power-cycle test.
