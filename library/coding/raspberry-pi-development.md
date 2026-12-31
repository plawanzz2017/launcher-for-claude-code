---
name: raspberry-pi-development
group: robotics-iot-embedded-systems
description: "Build Linux-based projects on Raspberry Pi: GPIO via libgpiod, I2C/SPI, camera, systemd services, headless setup. Pick it when the task needs a full OS rather than a bare microcontroller."
keywords_th: ["เขียนโปรแกรม Raspberry Pi", "ราสเบอร์รี่พาย", "GPIO Raspberry Pi", "ตั้งค่า I2C SPI", "systemd service", "รัน Python อัตโนมัติ", "Pi headless", "กล้อง Pi"]
keywords_en: ["libgpiod", "config.txt dtoverlay", "i2cdetect", "systemd unit", "vcgencmd get_throttled", "headless SSH", "Pi camera", "SD card corruption"]
related: ["python-developer", "linux-server-admin", "sensor-integration", "iot-architecture"]
defers_to: ["engineering-core"]
---
# raspberry-pi-development

## When to use
- Reading sensors or driving outputs from a Pi over GPIO, I2C, SPI or UART.
- Turning a script into a service that starts at boot and recovers after power loss.
- Diagnosing undervoltage, SD card corruption or timing jitter on a Pi-based robot or gateway.

## When NOT to use
- Hard real-time motor timing or tight interrupt latency belongs in `microcontroller-programming`.
- General server hardening belongs in `linux-server-admin`; pure Python application design belongs in `python-developer`.

## Procedure
1. Confirm the Pi model, OS release and kernel; GPIO behaviour and available libraries differ by model and release.
2. Respect electrical limits: GPIO is 3.3 V and not 5 V tolerant; check the documented per-pin current guidance before wiring LEDs or relays, and use a driver stage for loads.
3. Enable buses through raspi-config or dtoverlay lines in config.txt; verify with i2cdetect -y 1 or the SPI device nodes.
4. Use libgpiod (the sysfs interface is deprecated) for GPIO; for hardware-timed PWM use a hardware PWM overlay rather than software loops.
5. Remember Linux is not real-time: measure loop jitter, and offload time-critical control to an MCU over serial or I2C if jitter exceeds the control period.
6. Create a systemd unit with Restart=on-failure, a dedicated non-root user, and log to the journal.
7. Check power with vcgencmd get_throttled; use a rated supply, and reduce SD writes (log2ram or read-only root) for unattended units.
8. Define a safe shutdown or failsafe state for outputs when the service stops.

## Output
Source code, the systemd unit file, a config.txt change list, a wiring table, and a short test log.

## Verify
- get_throttled reports no undervoltage under full load.
- Killing the process or pulling power leaves outputs safe and the service returns after reboot.
- Measured loop jitter is below the control period requirement.
