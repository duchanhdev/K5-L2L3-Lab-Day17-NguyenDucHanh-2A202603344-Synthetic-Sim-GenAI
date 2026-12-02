"""Kiem chung nhan bang Grounding DINO (open-vocab detector theo van ban).

Grounding DINO doc prompt truc tiep ("a bus. a car. a person.") nen no
doc lap voi YOLO, dung nhu mot vot dong y thu nam cho consensus.
"""
import json
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

ROOT = Path(__file__).resolve().parents[1]
AI = ROOT / "ai_images"
OUT = ROOT / "out"
MODEL_ID = "IDEA-Research/grounding-dino-base"
BOX_THRESHOLD = 0.25
TEXT_THRESHOLD = 0.22


def main():
    processor = AutoProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForZeroShotObjectDetection.from_pretrained(MODEL_ID)
    model.eval()
    prompts = "a bus. a car. a person."
    out = {}
    for path in sorted(p for p in AI.iterdir() if p.suffix.lower() == ".png"):
        with Image.open(path) as im:
            W, H = im.size
            inputs = processor(images=im, text=prompts, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
        res = processor.post_process_grounded_object_detection(
            outputs, inputs.input_ids, threshold=BOX_THRESHOLD,
            text_threshold=TEXT_THRESHOLD, target_sizes=[(H, W)])
        rows = []
        for score, label, box in zip(res[0]["scores"], res[0]["labels"], res[0]["boxes"]):
            rows.append({"label": str(label).strip().lower(), "box": [float(v) for v in box],
                         "conf": float(score)})
        out[path.name] = rows
        print("%s: %d box (%s)" % (path.name, len(rows),
              " ".join("%s=%d" % (c, sum(1 for r in rows if r["label"] == c))
                       for c in ("bus", "car", "person"))))
    (OUT / "ai_grounding.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
