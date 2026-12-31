---
name: esp32-development
group: robotics-iot-embedded-systems
description: "Develop ESP32 firmware with ESP-IDF or Arduino-ESP32: Wi-Fi, BLE, FreeRTOS tasks, NVS, OTA, deep sleep. Pick it for connected IoT nodes and ESP32-specific pin and power pitfalls."
keywords_th: ["เขียนโปรแกรม ESP32", "ESP32 WiFi", "ESP32 บลูทูธ", "FreeRTOS ESP32", "OTA อัปเดตเฟิร์มแวร์", "โหมดประหยัดพลังงาน", "ESP-IDF", "บอร์ด IoT"]
keywords_en: ["ESP-IDF", "idf.py", "FreeRTOS task", "NVS flash", "OTA update", "deep sleep", "strapping pins", "brownout"]
related: ["microcontroller-programming", "mqtt-integration", "iot-architecture", "arduino-development"]
defers_to: ["engineering-core"]
---
# esp32-development

## When to use
- Building an ESP32 node that connects over Wi-Fi or BLE and publishes sensor data.
- Splitting work into FreeRTOS tasks, or fixing task watchdog and stack overflow resets.
- Adding OTA updates, NVS configuration storage or deep-sleep power saving.

## When NOT to use
- Plain AVR/Uno sketches belong in `arduino-development`; broker and topic design belongs in `mqtt-integration`.
- Fleet-level cloud and gateway design belongs in `iot-architecture`.

## Procedure
1. Confirm the exact chip variant (ESP32, S3, C3...) and module; pin capabilities differ and must be checked in its datasheet and technical reference.
2. Check pins: strapping pins (such as GPIO0, 2, 12, 15 on classic ESP32) affect boot; GPIO34-39 are input-only on classic ESP32; ADC2 conflicts with Wi-Fi on classic ESP32.
3. Set up the project with idf.py (set-target, menuconfig, build, flash, monitor) or the Arduino core; pin component versions.
4. Design tasks with explicit priorities and stack sizes; check high-water marks with uxTaskGetStackHighWaterMark; feed the task watchdog only from healthy loops.
5. Store config in NVS, never hard-code Wi-Fi or API secrets in source; load them at provisioning time.
6. Plan power: Wi-Fi transmit bursts need supply headroom; add bulk capacitance and watch for brownout resets.
7. For OTA, use a two-slot partition table and rollback on failed boot; secure boot and flash encryption burn eFuses irreversibly, so confirm with the owner first.
8. Test reconnect behaviour by dropping the access point and the broker.

## Output
Project source with sdkconfig, partition table, pin map, task and priority table, and a test log covering reconnect and OTA rollback.

## Verify
- Stack high-water marks leave margin for every task.
- Unplugging Wi-Fi triggers reconnect without a reset loop.
- A deliberately bad OTA image rolls back to the previous working slot.
