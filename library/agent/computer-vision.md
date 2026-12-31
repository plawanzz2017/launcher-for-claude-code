---
name: computer-vision
group: ai-ml-agent-engineering
description: "Design, train and evaluate image models for classification, detection or segmentation with leakage-safe splits, mAP/IoU metrics and export checks. Use when building a vision pipeline."
keywords_th: ["วิชั่นคอมพิวเตอร์", "ตรวจจับวัตถุ", "จำแนกภาพ", "เทรนโมเดลภาพ", "แบ่งส่วนภาพ", "ติดป้ายข้อมูลภาพ"]
keywords_en: ["object detection", "segmentation", "mAP", "IoU", "image classification", "data augmentation", "ONNX export", "annotation"]
related: ["image-understanding", "classification-model", "edge-ai", "model-evaluation"]
---
# computer-vision

## When to use
- Training a detector for defects, people or parts from labeled camera images.
- Choosing between classification, detection and segmentation for a visual inspection task.
- Preparing a vision model for deployment with latency and accuracy targets.

## When NOT to use
- Asking a multimodal LLM to describe or answer questions about images: use `image-understanding`.
- Vision for robot control and SLAM: use `computer-vision-robotics`.

## Procedure
1. Define the task type, classes, minimum object size in pixels, acceptable miss rate and false alarm rate, and target hardware and latency.
2. Audit the dataset: class balance, label format (box, polygon, mask), duplicates (perceptual hash), annotation consistency on a double-labeled sample.
3. Split by scene, camera, day or patient, never by random frame, so near-duplicates do not cross train and test.
4. Pick a pretrained backbone and fine-tune; confirm licence. Apply augmentations that match deployment (lighting, blur, rotation) and avoid ones that change the label.
5. Evaluate: precision, recall, per-class AP, mAP at IoU 0.5 and 0.5:0.95 for detection, mIoU or Dice for segmentation. Tune the confidence threshold on validation only.
6. Slice errors by lighting, size, occlusion and camera; review the confusion matrix and the worst false negatives by eye.
7. Export (for example ONNX), then re-measure accuracy and latency on target hardware, since quantization can shift scores.
8. Plan monitoring: input brightness and size drift, confidence histogram, periodic re-labeled samples.

## Output
A training and evaluation package: dataset audit, split manifest, config with seeds, metric tables per class and slice, error gallery, exported model with measured latency, and a monitoring plan.

## Verify
- No image hash or scene ID appears in both train and test manifests.
- Metrics are reproducible within a stated spread over at least 4 seeded runs.
- Exported model accuracy on the test set matches the original within the agreed tolerance.
