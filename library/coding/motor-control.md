---
name: motor-control
group: robotics-iot-embedded-systems
description: "Drive DC, stepper, servo and BLDC motors from firmware: H-bridge PWM, ramping, encoder feedback, current limits, stop paths. Pick it for actuator drive and motion-safety design."
keywords_th: ["ควบคุมมอเตอร์", "ขับมอเตอร์ DC", "สเต็ปเปอร์มอเตอร์", "เซอร์โวมอเตอร์", "H-bridge", "อ่านค่า encoder", "ปุ่มหยุดฉุกเฉิน", "จำกัดกระแสมอเตอร์"]
keywords_en: ["H-bridge PWM", "dead time shoot-through", "stepper microstepping", "quadrature encoder", "stall current", "acceleration ramp", "flyback diode", "deadman timeout"]
related: ["pid-control", "microcontroller-programming", "robot-dynamics", "sensor-integration"]
defers_to: ["engineering-core"]
---
# motor-control

## When to use
- Selecting a driver and writing firmware to run a brushed DC, stepper, hobby servo or BLDC motor.
- Reading a quadrature encoder to measure speed or position.
- Adding limit switches, current limiting and an emergency-stop path to a moving mechanism.

## When NOT to use
- Tuning gains for speed or position loops belongs in `pid-control`; path and trajectory planning belongs in `robot-motion-planning`.
- Computing torque and inertia requirements belongs in `robot-dynamics`.

## Procedure
1. Gather motor ratings: rated and stall current, voltage, steps per revolution or encoder counts, gear ratio; confirm the driver's current and voltage margin over stall current.
2. Choose the drive stage: H-bridge or driver IC with flyback protection; for half/full bridges insert dead time to prevent shoot-through.
3. Set PWM frequency above the audible range and within the driver's limits; verify the duty-to-speed mapping on the bench.
4. For steppers, set the current limit (driver Vref or equivalent per its datasheet), choose microstepping, and use acceleration ramps so the rotor does not lose steps.
5. Decode quadrature encoders at x4 resolution: counts per revolution = lines x 4; speed = delta counts / (CPR x delta t) x 60 for RPM.
6. Limit command slew rate and add current sensing with a stall cutoff.
7. Add a deadman timeout (motor stops if no command arrives within a set period), limit switches, and a hardware E-stop that removes motor power independent of firmware.
8. First test with the mechanism unloaded and clear of people, on a current-limited supply.

## Output
Driver firmware, a wiring and ratings table, parameter list (PWM frequency, ramp, current limit), and a safety test record.

## Verify
- Measured current stays below the driver and motor limits during a stall test.
- Cutting the command link or pressing E-stop stops motion within the stated time.
- Encoder counts return to the start value after a known number of revolutions.
