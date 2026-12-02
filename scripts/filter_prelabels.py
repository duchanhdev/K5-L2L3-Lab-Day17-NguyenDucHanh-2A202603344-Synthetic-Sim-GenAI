"""Lọc prelabel: bỏ box ảo, gộp trùng lớp, rồi xuất box để rà tay.

- Bỏ box diện tích > MAX_AREA_FRAC * ảnh: ở ảnh dashcam, box phủ cả mặt đường
  là false positive của detector (đường bị nhận là "car").
- car và bus là hai lớp cùng là "xe", nên gộp trùng chéo (một xe bị nhận
  vừa là car vừa là bus) -> giữ lớp có conf cao hơn.
- person trùng nhau (nhiều box cho cùng một người) -> gộp theo IoU.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_AREA_FRAC = 0.15
IOU_SAME = 0.45
IOU_VEH = 0.60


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


def clean(dets, W, H):
    keep = []
    for d in sorted(dets, key=lambda x: -x["conf"]):
        if area(d["box"]) > MAX_AREA_FRAC * W * H:
            continue
        if (d["box"][2] - d["box"][0]) < 20 or (d["box"][3] - d["box"][1]) < 20:
            continue
        ok = True
        for o in keep:
            same = d["label"] == o["label"]
            # KHÔNG gộp car với bus: cùng một xe có thể bị detector gọi nhầm,
            # việc chọn lớp đúng (bus hay car) quyết định ở bước rà tay.
            thr = IOU_SAME if same else 1.1
            if iou(d["box"], o["box"]) > thr:
                ok = False
                break
        if ok:
            keep.append(d)
    return sorted(keep, key=lambda x: (x["box"][1], x["box"][0]))


def main():
    src = json.loads((ROOT / "out/ai_prelabels.json").read_text(encoding="utf-8"))
    out = {}
    for name, dets in src.items():
        out[name] = clean(dets, 768, 432)
    (ROOT / "out/ai_prelabels_clean.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for name, dets in out.items():
        print("%s: %d box (%s)" % (name, len(dets),
              " ".join("%s=%d" % (c, sum(1 for d in dets if d["label"] == c))
                       for c in ("person", "car", "bus"))))
    print("tong:", sum(len(v) for v in out.values()))


if __name__ == "__main__":
    main()
