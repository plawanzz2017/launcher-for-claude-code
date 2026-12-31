---
name: iot-architecture
group: robotics-iot-embedded-systems
description: "Design end-to-end IoT architecture: device, gateway, broker and cloud layers, provisioning, OTA, security and data-rate sizing. Pick it before building a connected device fleet."
keywords_th: ["สถาปัตยกรรม IoT", "ออกแบบระบบ IoT", "เกตเวย์", "อัปเดต OTA", "ระบบอุปกรณ์เชื่อมต่อ", "ส่งข้อมูลเซนเซอร์ขึ้นคลาวด์", "provisioning อุปกรณ์"]
keywords_en: ["IoT reference architecture", "device provisioning", "OTA update", "gateway design", "telemetry sizing", "device identity", "fleet management"]
related: ["mqtt-integration", "edge-ai", "system-design", "sensor-integration"]
defers_to: ["ports"]
---
# iot-architecture

## When to use
- Planning a new sensor-to-cloud system with tens to thousands of devices.
- Choosing between direct-to-cloud, gateway-based and edge-processing topologies.
- Reviewing an existing IoT design for scaling, security or update gaps.

## When NOT to use
- Detailed broker topics, QoS and ACLs: `mqtt-integration`.
- Deploying models on constrained devices: `edge-ai`.

## Procedure
1. List devices, MCU class, power source (battery or mains), radio (Wi-Fi, BLE, LoRa, cellular) and environment limits.
2. Size traffic: devices x messages per hour x payload bytes, plus protocol overhead; compare against link cost, duty cycle and battery life.
3. Choose layers: device, gateway, broker, ingestion, storage (time series), application; mark which logic runs at the edge.
4. Define unique device identity and provisioning: per-device certificates or keys injected at manufacture, never shared secrets; plan revocation.
5. Design OTA: signed images, rollback on failed boot, staged rollout, battery and connectivity preconditions.
6. Design offline behavior: local buffering, retry with backoff, clock sync, idempotent message IDs.
7. Assign network ports through the project port registry instead of defaults.
8. List failure modes: broker outage, flapping connections, clock drift, stolen device.

## Output
Architecture diagram, data-rate table, identity and OTA design, risk list and open decisions.

## Verify
- Throughput and storage figures reproduce from the stated inputs.
- A single compromised device cannot read other devices' data.
- A failed OTA leaves the device bootable.
