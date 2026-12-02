"""Gom box de quan bang nhung model de gia tri on dinh hon.

Chay 4 detector:
  - yolo26x (COCO 80 lop)
  - yolo26s (COCO 80 lop)
  - yoloe-26s-seg voi prompt "person, car, bus"
  - yoloe-26s-seg voi prompt "pedestrian, passenger car, city bus, motorcyclist"

Moi box duoc gom theo IoU >= 0.5 (cung lop hoac cung nhom xe) va chi giu lai
ung vien co it nhat 2 phieu dong y. Ket qua ghi ra out/ai_candidates.json.
"""
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from ultralytics import YOLO, YOLOE

ROOT = Path(__file__).resolve().parents[1]
AI = ROOT / "ai_images"
OUT = ROOT / "out"
MODELS = Path(os.environ.get("LAB_MODELS", ROOT / "models"))

IOU_GROUP = 0.5
MIN_VOTES = 2
MIN_SIDE = 20

PROMPTS = [
    ["person", "car", "bus"],
    ["pedestrian", "passenger car", "city bus", "motorcyclist"],
]


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    inter = (x2 - x1) * (y2 - y1)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua


def norm_coco(name):
    if name in ("person", "car", "bus"):
        return name
    if name == "truck":
        return "car"
    if name in ("bicycle", "motorcycle"):
        return None          # khong gan xe may, chi gan nguoi lai
    return None


def run_coco(model, path):
    r = model(str(path), conf=0.12, imgsz=768, verbose=False, device="cpu")[0]
    out = []
    for i in range(len(r.boxes)):
        name = norm_coco(model.names[int(r.boxes.cls[i])])
        if name is None:
            continue
        out.append({"label": name, "box": [float(v) for v in r.boxes.xyxy[i]],
                    "conf": float(r.boxes.conf[i])})
    return out


def run_ov(model, path, names):
    r = model(str(path), conf=0.18, imgsz=768, verbose=False, device="cpu")[0]
    out = []
    for i in range(len(r.boxes)):
        raw = names[int(r.boxes.cls[i])]
        label = raw
        if raw in ("pedestrian", "motorcyclist"):
            label = "person"
        elif raw in ("passenger car",):
            label = "car"
        elif raw in ("city bus",):
            label = "bus"
        elif raw not in ("person", "car", "bus"):
            label = None
        if label is None:
            continue
        d = {"label": label, "box": [float(v) for v in r.boxes.xyxy[i]],
             "conf": float(r.boxes.conf[i])}
        if r.masks is not None and i < len(r.masks.data):
            mk = r.masks.data[i].cpu().numpy()
            ys, xs = np.nonzero(mk)
            if xs.size >= 40:
                d["mask_box"] = [float(xs.min()), float(ys.min()),
                                 float(xs.max()) + 1, float(ys.max()) + 1]
        out.append(d)
    return out


def group(dets):
    """Gom cac box cung lop (hoac cung nhom xe) de cham diem consensus."""
    clusters = []
    for d in dets:
        placed = False
        for c in clusters:
            same = c["label"] == d["label"]
            veh = {c["label"], d["label"]} <= {"car", "bus"}
            if not (same or veh):
                continue
            if any(iou(d["box"], m["box"]) >= IOU_GROUP for m in c["members"]):
                c["members"].append(d)
                placed = True
                break
        if not placed:
            clusters.append({"label": d["label"], "members": [d]})
    return clusters


def merge(cluster):
    """Gop box thanh mot hop: dung median cua canh, lay theo phieu dong y nhat."""
    votes = defaultdict(float)
    for m in cluster["members"]:
        votes[m["label"]] += m["conf"]
    label = max(votes, key=votes.get)
    members = [m for m in cluster["members"] if m["label"] == label] or cluster["members"]
    cand = [m.get("mask_box") or m["box"] for m in members]
    box = []
    for k in range(4):
        box.append(float(np.median([c[k] for c in cand])))
    conf = float(max(m["conf"] for m in cluster["members"]))
    return {"label": label, "box": box, "conf": conf,
            "votes": len(cluster["members"]), "src": sorted({m["src"] for m in members})}


def main():
    files = sorted(p for p in AI.iterdir() if p.suffix.lower() == ".png")
    coco_x = YOLO(str(MODELS / "yolo26x.pt"))
    coco_s = YOLO(str(MODELS / "yolo26s.pt"))
    cwd = os.getcwd()
    os.chdir(MODELS)
    try:
        ovs = []
        for names in PROMPTS:
            m = YOLOE(str(MODELS / "yoloe-26s-seg.pt"))
            m.set_classes(names, m.get_text_pe(names))
            ovs.append((m, names))
    finally:
        os.chdir(cwd)

    result = {}
    for path in files:
        dets = []
        for d in run_coco(coco_x, path):
            d["src"] = "yolo26x"
            dets.append(d)
        for d in run_coco(coco_s, path):
            d["src"] = "yolo26s"
            dets.append(d)
        for m, names in ovs:
            for d in run_ov(m, path, names):
                d["src"] = "yoloe:" + names[0]
                dets.append(d)
        with Image.open(path) as im:
            W, H = im.size
        keep = []
        for c in group(dets):
            if len(c["members"]) < MIN_VOTES:
                continue
            e = merge(c)
            b = e["box"]
            if b[2] - b[0] < MIN_SIDE or b[3] - b[1] < MIN_SIDE:
                continue
            if (b[2] - b[0]) * (b[3] - b[1]) > 0.15 * W * H:
                continue
            b = [max(0.0, min(W - 1.0, b[0])), max(0.0, min(H - 1.0, b[1])),
                 max(0.0, min(W - 1.0, b[2])), max(0.0, min(H - 1.0, b[3]))]
            e["box"] = [round(v, 1) for v in b]
            keep.append(e)
        keep.sort(key=lambda x: (x["box"][1], x["box"][0]))
        result[path.name] = keep
        print("%s: %d box (%s)" % (path.name, len(keep),
              " ".join("%s=%d" % (c, sum(1 for d in keep if d["label"] == c))
                       for c in ("person", "car", "bus"))))
    (OUT / "ai_candidates.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("tong:", sum(len(v) for v in result.values()))


if __name__ == "__main__":
    main()
