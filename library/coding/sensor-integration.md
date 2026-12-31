---
name: sensor-integration
group: robotics-iot-embedded-systems
description: "Connect and read sensors reliably: I2C/SPI/UART/analog wiring, ADC scaling, calibration, filtering, fault detection. Pick it when raw readings are noisy, wrong or intermittent."
keywords_th: ["เชื่อมต่อเซนเซอร์", "อ่านค่าเซนเซอร์", "สอบเทียบเซนเซอร์", "กรองสัญญาณรบกวน", "I2C ไม่ตอบสนอง", "แปลงค่า ADC", "เซนเซอร์ระยะทาง", "ค่าเซนเซอร์เพี้ยน"]
keywords_en: ["I2C pull-up", "SPI mode CPOL CPHA", "ADC resolution LSB", "two-point calibration", "median filter", "sensor fusion", "ultrasonic time of flight", "plausibility check"]
related: ["microcontroller-programming", "arduino-development", "hardware-debugging", "computer-vision-robotics"]
---
# sensor-integration

## When to use
- Wiring a new I2C, SPI, UART or analog sensor and getting the first valid reading.
- Readings are noisy, drift, or are off by a constant or scale factor and need calibration.
- A bus device disappears intermittently or the address scan finds nothing.

## When NOT to use
- Camera and image pipelines belong in `computer-vision-robotics`; probing a dead board with instruments belongs in `hardware-debugging`.
- Closing a control loop around the reading belongs in `pid-control`.

## Procedure
1. Read the datasheet for supply range, logic level, interface, address, conversion time, and output units; list anything to confirm.
2. Match logic levels (use a level shifter between 3.3 V and 5 V parts) and check pull-up values against bus speed and capacitance for I2C.
3. Verify the link first: I2C address scan, WHO_AM_I or ID register read, SPI mode (CPOL/CPHA) and bit order from the datasheet timing diagram.
4. Convert raw counts to units: for an N-bit ADC, LSB = Vref / 2^N; account for dividers, reference accuracy and sensor transfer function (for ultrasonic, distance = echo time x speed of sound / 2, with temperature compensation).
5. Calibrate: two-point fit y = gain x raw + offset against known references; store coefficients with a version.
6. Filter by need: median for spikes, exponential moving average (y += alpha(x - y)) for noise; sample at least 2x the signal bandwidth and add anti-alias filtering for analog inputs.
7. Add fault detection: timeout, out-of-range, stuck-at and rate-of-change checks, with a defined fallback value.
8. Log raw and filtered data over a long run to check drift.

## Output
A driver or read routine, wiring and bus table, calibration coefficients with their reference points, filter parameters, and a captured data log.

## Verify
- Readings at two known reference points land within the datasheet accuracy.
- Unplugging the sensor raises the fault flag within the timeout.
- Noise standard deviation at rest drops after filtering without excess lag.
