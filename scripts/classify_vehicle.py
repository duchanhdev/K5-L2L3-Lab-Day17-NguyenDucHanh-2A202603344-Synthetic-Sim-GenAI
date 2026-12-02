"""Phan loai lai car/bus bang YOLOE single-class prompt tren TOAN ANH.

YOLO COCO hay nham "bus" thanh "car". Cach nay chay YOLOE rieng hai lan:
  - prompt ["bus"] -> lay danh sach bbox xe buyt
  - prompt ["car"] -> lay danh sach bbox o to
roi doi chieu tung vung box ung vien de chon lop nao khop tot nhat.

Diem khop = IoU(box, box) * conf. Neu khong vut qua nguong thi dung phieu
dong y cua detector goc (COCO) de quyet dinh.
"""
import json
import os
from pathlib import Path

from ultralytics import YOLOE

ROOT = Path(__file__).resolve().parents[1]
AI = ROOT / "ai_images"
OUT = ROOT / "out"
MODELS = Path(os.environ.get("LAB_MODELS", ROOT / "models"))

CONF = 0.12
MIN_MATCH = 0.10


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    inter = (x2 - x1) * (y2 - y1)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua


def detect_all(model, path):
    r = model(str(path), conf=CONF, imgsz=768, verbose=False, device="cpu")[0]
    out = []
    for i in range(len(r.boxes)):
        out.append({"box": [float(v) for v in r.boxes.xyxy[i]], "conf": float(r.boxes.conf[i])})
    return out


def best_match(dets, box):
    best = 0.0
    for d in dets:
        ov = iou(d["box"], box)
        if ov > 0:
            best = max(best, ov * d["conf"])
    return best


def main():
    src = json.loads((ROOT / "out/ai_candidates.json").read_text(encoding="utf-8"))
    cwd = os.getcwd()
    os.chdir(MODELS)
    try:
        m_bus = YOLOE(str(MODELS / "yoloe-26s-seg.pt"))
        m_bus.set_classes(["bus"], m_bus.get_text_pe(["bus"]))
        m_car = YOLOE(str(MODELS / "yoloe-26s-seg.pt"))
        m_car.set_classes(["car"], m_car.get_text_pe(["car"]))
    finally:
        os.chdir(cwd)

    out = {}
    for name, dets in src.items():
        path = AI / name
        buses = detect_all(m_bus, path)
        cars = detect_all(m_car, path)
        rows = []
        for d in dets:
            row = dict(d)
            if d["label"] in ("car", "bus"):
                sb = best_match(buses, d["box"])
                sc = best_match(cars, d["box"])
                row["bus_score"] = round(sb, 3)
                row["car_score"] = round(sc, 3)
                if max(sb, sc) < MIN_MATCH:
                    # khong model single-class nao dong y -> giu lop detector goc
                    row["label"] = d["label"]
                    row["class_src"] = "consensus"
                elif sb >= sc:
                    row["label"] = "bus"
                    row["class_src"] = "yoloe-bus"
                else:
                    row["label"] = "car"
                    row["class_src"] = "yoloe-car"
            rows.append(row)
        out[name] = rows
        veh = [(r["label"], [int(v) for v in r["box"]], r.get("bus_score"), r.get("car_score"),
                r.get("class_src")) for r in rows if r["label"] in ("car", "bus")]
        print("%s: %s" % (name, veh))
    (OUT / "ai_labeled.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
