"""Hop nhat nhan cuoi: consensus YOLO + Grounding DINO, chi giu 3 lop de bai.

Input : out/ai_labeled.json  (YOLO26x + YOLO26s + YOLOE, da phan loai car/bus)
        out/ai_grounding.json (Grounding DINO base, prompt "a bus. a car. a person.")
Output: out/ai_final.json

Quy tac cuoi (theo GUIDE muc 3):
  - Chi 3 lop: person, car, bus. Bo moi lop khac (xe may, xe dap, ...).
  - Gop box cung lop chong nhau (IoU >= 0.30) -> median canh.
  - Box nam trong box khac cung lop -> bo box nho hon.
  - Bo box nho < 20 px canh (GUIDE) va box phu ca anh.
  - Box chi co mot nguon yeu (Grounding DINO rieng) -> chi giu khi do tin cay cao.
  - occluded = 1 khi bi che boi vat khac lon hon, day cua vat che >= day cua vat bi che.
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIN_SIDE = 20
SAME_IOU = 0.30
OCCL_COVER = 0.20
BOX_FILL = 0.80
CLASSES = ("person", "car", "bus")
GROUNDING_MIN_CONF = 0.25
SOLO_MIN_CONF = 0.50
MAX_AREA_FRAC = 0.15
# Xeo dai ngan (duong/mat dat bi nhan nham): rong > 3.5 lan cao va thap < 60 px
STRIP_RATIO = 3.5
STRIP_HEIGHT = 60


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    inter = (x2 - x1) * (y2 - y1)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua


def cover(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    inter = (x2 - x1) * (y2 - y1)
    aa = (a[2] - a[0]) * (a[3] - a[1])
    return inter / aa if aa else 0.0


def area(b):
    return (b[2] - b[0]) * (b[3] - b[1])


def merge_same(dets):
    out = []
    for d in sorted(dets, key=lambda x: -x["conf"]):
        hit = None
        for o in out:
            if o["label"] == d["label"] and iou(d["box"], o["box"]) >= SAME_IOU:
                hit = o
                break
        if hit:
            hit["members"].append(d)
        else:
            out.append({"label": d["label"], "box": list(d["box"]), "conf": d["conf"],
                        "members": [d]})
    for g in out:
        g["box"] = [round(float(statistics.median([m["box"][k] for m in g["members"]])), 1)
                    for k in range(4)]
        g["conf"] = max(m["conf"] for m in g["members"])
        g["support"] = sum(m.get("votes", 1) for m in g["members"])
        g["has_grounding"] = any(m.get("src") == "grounding-dino" for m in g["members"])
    return out


def drop_nested(dets):
    keep = []
    for d in dets:
        if any(o is not d and o["label"] == d["label"]
               and cover(d["box"], o["box"]) >= BOX_FILL and area(o["box"]) > area(d["box"])
               for o in dets):
            continue
        keep.append(d)
    return keep


def set_occluded(dets):
    for d in dets:
        d["occluded"] = "0"
        for o in dets:
            if o is d or area(o["box"]) <= area(d["box"]):
                continue
            if cover(d["box"], o["box"]) >= OCCL_COVER and o["box"][3] >= d["box"][3]:
                d["occluded"] = "1"
                break
    return dets


def grounding_rows(rows):
    out = []
    for r in rows:
        label = r["label"].replace("a ", "").strip().lower()
        if label not in CLASSES or r["conf"] < GROUNDING_MIN_CONF:
            continue
        b = r["box"]
        if area(b) > MAX_AREA_FRAC * 768 * 432:
            continue
        out.append({"label": label, "box": b, "conf": r["conf"], "votes": 1,
                    "src": "grounding-dino"})
    return out


def keep_box(g):
    b = g["box"]
    w, h = b[2] - b[0], b[3] - b[1]
    if w < MIN_SIDE or h < MIN_SIDE:
        return False
    if area(b) > MAX_AREA_FRAC * 768 * 432:
        return False
    if g["label"] in ("car", "bus") and w / h > STRIP_RATIO and h < STRIP_HEIGHT:
        return False
    if g["support"] <= 1 and not g["has_grounding"]:
        return False
    if g["support"] <= 1 and g["conf"] < SOLO_MIN_CONF:
        return False
    return True


def main():
    yolo = json.loads((ROOT / "out/ai_labeled.json").read_text(encoding="utf-8"))
    ground = json.loads((ROOT / "out/ai_grounding.json").read_text(encoding="utf-8"))
    out = {}
    for name, dets in yolo.items():
        rows = [d for d in dets if d["label"] in CLASSES]
        rows += grounding_rows(ground.get(name, []))
        groups = merge_same(rows)
        keep = [g for g in groups if keep_box(g)]
        keep = drop_nested(keep)
        keep = set_occluded(keep)
        keep.sort(key=lambda x: (x["box"][1], x["box"][0]))
        out[name] = [{"label": g["label"], "box": g["box"], "conf": round(g["conf"], 3),
                      "support": g["support"], "occluded": g["occluded"]} for g in keep]
        print("%s: %d box (%s) occluded=%d" % (
            name, len(keep),
            " ".join("%s=%d" % (c, sum(1 for g in keep if g["label"] == c)) for c in CLASSES),
            sum(1 for g in keep if g["occluded"] == "1")))
    (ROOT / "out/ai_final.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("tong:", sum(len(v) for v in out.values()))


if __name__ == "__main__":
    main()
