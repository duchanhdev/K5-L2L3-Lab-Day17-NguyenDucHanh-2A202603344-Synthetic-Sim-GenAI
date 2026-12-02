"""Sinh prelabel cuối cho ai_images/.

Pipeline:
  1. YOLO26x (COCO 80 lớp) + YOLOE-26s-seg (open-vocab 'person','car','bus') -> ứng viên box.
  2. YOLOE cho mask instance -> box sát phần nhìn thấy (GUIDE: "Box sát phần nhìn thấy").
  3. SAM (mobile_sam) dùng box YOLO26x làm prompt -> mask sắc nét hơn -> box sát.
  4. Gộp trùng lớp, lọc box < 20x20 px, loại box phủ quá nhiều ảnh (đường bị nhận nhầm).
  5. Tính occluded: vật bị che bởi vật khác ở phía trước -> occluded=1.

Xuất out/ai_prelabels.json và out/overlay/<name>.png để rà tay.
"""
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from ultralytics import SAM, YOLO, YOLOE

ROOT = Path(__file__).resolve().parents[1]
AI = ROOT / "ai_images"
OUT = ROOT / "out"
# Thu muc chua model (.pt). Dat bien moi truong LAB_MODELS de chay lai pipeline.
MODELS = Path(os.environ.get("LAB_MODELS", ROOT / "models"))
OUT.mkdir(exist_ok=True)
(OUT / "overlay").mkdir(exist_ok=True)

CLASSES = ["person", "car", "bus"]
CONF_COCO = 0.15
CONF_OV = 0.20
MIN_SIDE = 20
IOU_SAME = 0.45
MAX_AREA_FRAC = 0.15
COL = {"person": (0, 255, 0), "car": (255, 200, 0), "bus": (0, 160, 255)}


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    inter = (x2 - x1) * (y2 - y1)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua


def area(b):
    return (b[2] - b[0]) * (b[3] - b[1])


def nms(dets, thr=IOU_SAME):
    keep = []
    for d in sorted(dets, key=lambda x: -x["conf"]):
        if all(d["label"] != o["label"] or iou(d["box"], o["box"]) <= thr for o in keep):
            keep.append(d)
    return keep


def detect(path, coco, ov):
    dets = []
    r = coco(str(path), conf=CONF_COCO, imgsz=768, verbose=False, device="cpu")[0]
    for i in range(len(r.boxes)):
        name = coco.names[int(r.boxes.cls[i])]
        if name == "truck":
            name = "car"
        if name in CLASSES:
            dets.append({"label": name, "box": [float(v) for v in r.boxes.xyxy[i]],
                         "conf": float(r.boxes.conf[i]), "src": "coco"})
    r = ov(str(path), conf=CONF_OV, imgsz=768, verbose=False, device="cpu")[0]
    for i in range(len(r.boxes)):
        name = ov.names[int(r.boxes.cls[i])]
        if name in ("truck", "van"):
            name = "car"
        elif name == "minibus":
            name = "bus"
        if name not in CLASSES:
            continue
        d = {"label": name, "box": [float(v) for v in r.boxes.xyxy[i]],
             "conf": float(r.boxes.conf[i]), "src": "yoloe"}
        if r.masks is not None and i < len(r.masks.data):
            mk = r.masks.data[i].cpu().numpy()
            ys, xs = np.nonzero(mk)
            if xs.size >= 30:
                d["mask_box"] = [float(xs.min()), float(ys.min()), float(xs.max()) + 1, float(ys.max()) + 1]
        dets.append(d)
    return dets


def refine(sam, path, dets):
    """SAM với box gốc làm prompt -> mask -> box sát phần nhìn thấy."""
    if not dets:
        return []
    prompts = [[d["box"][0], d["box"][1], d["box"][2], d["box"][3]] for d in dets]
    r = sam(str(path), bboxes=prompts, device="cpu", verbose=False)[0]
    masks = r.masks.data.cpu().numpy() if r.masks is not None else None
    for i, d in enumerate(dets):
        cand = d.get("mask_box")
        if masks is not None and i < len(masks):
            sub = masks[i]
            ys, xs = np.nonzero(sub)
            if xs.size >= 30:
                cand = [float(xs.min()), float(ys.min()), float(xs.max()) + 1, float(ys.max()) + 1]
        if cand is None:
            continue
        x1, y1, x2, y2 = d["box"]
        w, h = x2 - x1, y2 - y1
        # box mới phải bám sát box cũ, không tràn quá 20% mỗi cạnh
        if (cand[0] > x1 - 0.2 * w and cand[1] > y1 - 0.2 * h
                and cand[2] < x2 + 0.2 * w and cand[3] < y2 + 0.2 * h):
            d["box"] = [round(v, 1) for v in cand]
            d["src"] += "+sam"
    return dets


def occlusion(dets):
    """Vật bị che bởi vật khác: so box giao nhau, vật nhỏ hơn nằm sau -> occluded=1."""
    for i, d in enumerate(dets):
        d["occluded"] = "0"
    for i, a in enumerate(dets):
        for j, b in enumerate(dets):
            if i == j:
                continue
            if iou(a["box"], b["box"]) <= 0.05:
                continue
            # b che a khi b ở phía trước: diện tích b lớn hơn a và chồng lấn > 40% a
            ov = iou(a["box"], b["box"])
            if area(b["box"]) > area(a["box"]) and ov > 0.2:
                a["occluded"] = "1"
    return dets


def main():
    files = sorted(p for p in AI.iterdir() if p.suffix.lower() == ".png")
    coco = YOLO(str(MODELS / "yolo26x.pt"))
    cwd = os.getcwd()
    os.chdir(MODELS)
    try:
        ov = YOLOE(str(MODELS / "yoloe-26s-seg.pt"))
        names = ["person", "car", "bus", "truck", "van", "minibus"]
        ov.set_classes(names, ov.get_text_pe(names))
    finally:
        os.chdir(cwd)
    sam = SAM(str(MODELS / "mobile_sam.pt"))

    result = {}
    for path in files:
        dets = detect(path, coco, ov)
        dets = [d for d in dets
                if (d["box"][2] - d["box"][0]) >= MIN_SIDE and (d["box"][3] - d["box"][1]) >= MIN_SIDE]
        dets = nms(dets)
        dets = refine(sam, path, dets)
        dets = nms(dets)
        with Image.open(path) as im:
            W, H = im.size
        keep = []
        for d in dets:
            b = [max(0.0, min(W - 1.0, d["box"][0])), max(0.0, min(H - 1.0, d["box"][1])),
                 max(0.0, min(W - 1.0, d["box"][2])), max(0.0, min(H - 1.0, d["box"][3]))]
            if b[2] - b[0] < MIN_SIDE or b[3] - b[1] < MIN_SIDE:
                continue
            if area(b) > MAX_AREA_FRAC * W * H:
                continue
            d["box"] = [round(v, 1) for v in b]
            keep.append(d)
        keep = sorted(keep, key=lambda x: (x["box"][1], x["box"][0]))
        keep = occlusion(keep)
        result[path.name] = keep

        im = Image.open(path).convert("RGB")
        dr = ImageDraw.Draw(im)
        for i, d in enumerate(keep):
            c = COL[d["label"]]
            bb = [int(v) for v in d["box"]]
            dr.rectangle(bb, outline=c, width=2)
            dr.text((bb[0] + 2, bb[1] + 2), "%s%d%s" % (d["label"][0], i, "o" if d["occluded"] == "1" else ""), fill=c)
        im.save(OUT / "overlay" / path.name)
        print("%s: %d box (%s)" % (path.name, len(keep),
              " ".join("%s=%d" % (c, sum(1 for d in keep if d["label"] == c)) for c in CLASSES)))
    (OUT / "ai_prelabels.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("tong:", sum(len(v) for v in result.values()))


if __name__ == "__main__":
    main()
