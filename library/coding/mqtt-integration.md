---
name: mqtt-integration
group: robotics-iot-embedded-systems
description: "Integrate devices and services over MQTT: topic hierarchy, QoS, retained and last-will messages, TLS and broker ACLs. Pick it for broker and client design or message-flow bugs."
keywords_th: ["MQTT", "โบรกเกอร์ MQTT", "หัวข้อ topic", "QoS", "ส่งข้อมูลอุปกรณ์", "last will", "เชื่อมต่อ ESP32 กับ broker"]
keywords_en: ["MQTT broker", "topic hierarchy", "QoS levels", "retained message", "last will", "keepalive", "Mosquitto EMQX"]
related: ["iot-architecture", "esp32-development", "sensor-integration", "api-integration"]
defers_to: ["ports"]
---
# mqtt-integration

## When to use
- Connecting sensors or robots to a broker and designing the topic tree.
- Messages are lost, duplicated, delayed or arrive out of order.
- Hardening a broker with TLS, authentication and per-client ACLs.

## When NOT to use
- Overall fleet and cloud layout: `iot-architecture`.
- REST or webhook style integration: `api-integration`.

## Procedure
1. List publishers, subscribers, message rates, payload sizes and delivery needs per flow.
2. Design topics as site/device-id/function/measurement; avoid leading slash, put no data in wildcards, and keep device ID in the topic for ACL matching.
3. Choose QoS per flow: 0 for high-rate telemetry, 1 for commands that tolerate duplicates (make handlers idempotent), 2 only when duplicates are harmful.
4. Use retained messages for last known state and a last-will on a status topic; set keepalive to match link quality.
5. Define payload format (JSON or binary) with version field, timestamp and units.
6. Secure: TLS, unique client ID and credentials per device from a secrets store, ACL allowing each client only its own topics.
7. Get the broker port from the project port registry; do not reuse a default blindly.
8. Test with a client tool: kill the network, restart the broker, send oversized payloads, and observe reconnect and session behavior.

## Output
Topic table, QoS and retain decisions, ACL rules, client configuration sample without secrets, and test results.

## Verify
- A client cannot publish or subscribe outside its ACL.
- Unplugging a device publishes the last-will once.
- No message loss on a QoS 1 flow across a broker restart.
