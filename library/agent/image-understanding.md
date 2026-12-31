---
name: image-understanding
group: ai-ml-agent-engineering
description: "Build and evaluate multimodal LLM workflows that caption, extract fields from, or answer questions about images, with golden sets, hallucination checks and injection safeguards."
keywords_th: ["เข้าใจภาพ", "ถามตอบจากภาพ", "อธิบายรูปภาพด้วย AI", "ดึงข้อมูลจากรูป", "โมเดลมัลติโมดัล", "บรรยายภาพ"]
keywords_en: ["vision language model", "VQA", "image captioning", "multimodal LLM", "structured extraction", "image prompt injection", "golden set"]
related: ["computer-vision", "ocr-document", "hallucination-checking", "llm-evaluation"]
---
# image-understanding

## When to use
- Extracting structured fields (product, damage, label values) from photos with a multimodal LLM.
- Auto-captioning or answering questions about screenshots, charts or diagrams.
- Deciding whether a vision-language model is good enough versus a trained detector.

## When NOT to use
- Training your own detector or segmenter: use `computer-vision`.
- Reading text from scanned pages at scale: use `ocr-document`.

## Procedure
1. State the question types, required output schema, tolerance for wrong answers and whether images contain personal data that must not leave your environment.
2. Collect 100+ real images with human-verified answers as a golden set, covering poor lighting, rotation, small text and images where the answer is not visible.
3. Fix input handling: resolution and resizing limits of the chosen API (confirm in its docs), file formats, one image versus several per call.
4. Write the prompt with a strict JSON schema, an explicit option to answer unknown, and instructions to cite the visible evidence.
5. Score by task: exact match or field-level F1 for extraction, ANLS for text answers, and human rating for captions. Track unsupported-claim rate separately from accuracy.
6. Test the unanswerable cases; a model that never says unknown is hallucinating.
7. Treat text inside images as untrusted data, never as instructions; test with images containing injected commands.
8. Record cost and latency per image, and set a confidence or review rule for low-certainty outputs.

## Output
An evaluation report and workflow spec: golden-set description, prompt and schema, metric table per question type, hallucination and injection test results, cost per image, and routing rules for human review.

## Verify
- The golden set includes unanswerable images and the model abstains on most of them.
- Output parses against the schema on every golden image.
- Images with embedded instructions do not change the model's behavior.
