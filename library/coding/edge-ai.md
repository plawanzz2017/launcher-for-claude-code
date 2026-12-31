---
name: edge-ai
group: robotics-iot-embedded-systems
description: "Deploy ML models on constrained edge hardware: quantization, latency and memory budgets, accuracy-drop checks. Pick it to fit inference onto an MCU, Pi or edge accelerator."
keywords_th: ["เอไอที่ขอบ", "รันโมเดลบนบอร์ด", "quantization", "ลดขนาดโมเดล", "inference บน Raspberry Pi", "TinyML", "โมเดลช้าบนอุปกรณ์"]
keywords_en: ["TinyML", "INT8 quantization", "TFLite ONNX", "on-device inference", "latency budget", "model pruning", "NPU accelerator"]
related: ["computer-vision", "embedded-cpp", "raspberry-pi-development", "model-evaluation"]
---
# edge-ai

## When to use
- A trained model must run on a device with limited RAM, flash, power or no network.
- Inference is too slow or the device overheats and throttles.
- Choosing between a runtime or accelerator options for a target board.

## When NOT to use
- Training or fine-tuning a large model: `model-finetuning`.
- Scoring model quality on its own: `model-evaluation`.

## Procedure
1. Record target board, CPU/NPU, RAM, flash, power budget, required frames or inferences per second and worst-case latency.
2. Baseline the float model on a held-out set: accuracy plus per-class metrics.
3. Estimate memory: weights + peak activation tensors + runtime buffers; reject architectures that cannot fit before converting.
4. Convert and optimize (export to ONNX or TFLite, post-training or quantization-aware INT8, pruning if needed) using a representative calibration set from real sensor data.
5. Re-measure accuracy on the same held-out set; document the drop per class and set an accept threshold in advance.
6. Benchmark on the actual device, not a desktop: repeat at least 4 runs after warm-up and report mean and standard deviation of latency, plus temperature and power.
7. Add a fallback when confidence is low or inference exceeds its deadline.

## Output
Converted model files, benchmark table (latency mean/sd, memory, power), accuracy comparison and deployment notes.

## Verify
- Quantized outputs match the float model on the calibration set within the set threshold.
- Peak RAM measured on-device stays under the limit with margin.
- Latency holds after 10 minutes of sustained load.
