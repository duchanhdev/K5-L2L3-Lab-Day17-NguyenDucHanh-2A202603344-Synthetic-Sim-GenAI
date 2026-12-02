"""Ghi ai_images/boxes.xml tu out/ai_final.json (CVAT for images 1.1).

Dung format dung voi scripts/label_ai.py --resume ai_images/boxes.xml
(doi chieu qua simkit.cvat.parse_xml).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from simkit.cvat import write_xml  # noqa: E402

TASK_NAME = "Day17-ai-images"
CLASSES = ("person", "car", "bus")


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "out/ai_final.json")
    data = json.loads(src.read_text(encoding="utf-8"))
    images = {p.name: (768, 432) for p in sorted((ROOT / "ai_images").iterdir())
              if p.suffix.lower() == ".png"}
    missing = set(images) - set(data)
    if missing:
        sys.exit(f"Thieu anh trong {src}: {sorted(missing)}")
    found = {}
    for name, rows in data.items():
        boxes = []
        for row in rows:
            if row["label"] not in CLASSES:
                continue
            x1, y1, x2, y2 = (int(round(v)) for v in row["box"])
            x1 = max(0, min(x1, images[name][0] - 1))
            y1 = max(0, min(y1, images[name][1] - 1))
            x2 = max(x1 + 1, min(x2, images[name][0]))
            y2 = max(y1 + 1, min(y2, images[name][1]))
            boxes.append({"label": row["label"], "bounds": [x1, y1, x2, y2],
                          "occluded": "1" if str(row.get("occluded")) == "1" else "0",
                          "attributes": {"truncated": "false", "source": "fixed"}})
        found[name] = boxes
    out = ROOT / "ai_images/boxes.xml"
    write_xml(out, TASK_NAME, images, found)
    total = sum(len(v) for v in found.values())
    per = {c: sum(1 for v in found.values() for b in v if b["label"] == c) for c in CLASSES}
    print(f"Da ghi {out}: {total} box tren {len(found)} anh -> {per}")


if __name__ == "__main__":
    main()
