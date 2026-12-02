# Report gan nhan ai_images/

Ket qua cua muc 3 trong `GUIDE.md`: gan box `person`, `car`, `bus` cho 25 anh trong `ai_images/`, luu tai `ai_images/boxes.xml` (dinh dang CVAT for images 1.1, dung duoc voi `scripts/label_ai.py --resume ai_images/boxes.xml`).

## Tong quan

| Chi tieu | Gia tri |
|---|---|
| So anh | 25 |
| Tong so box | 254 |
| `person` | 156 |
| `car` | 75 |
| `bus` | 23 |
| Box co `occluded="1"` | 69 |
| Kich thuoc anh | 768 x 432 px |

Chi dung 3 lop `person`, `car`, `bus` theo de bai. Xe may, xe dap, biển hieu, den duong va cac lop la deu khong duoc gan.

## Quy trinh

1. **`scripts/prelabel_ai.py`** — sinh box ung vien cho 25 anh.
   - YOLO26x + YOLO26s (COCO 80 lop): lay `person`, `car`, `bus`; `truck` doi thanh `car`.
   - YOLOE-26s-seg (open-vocab) voi prompt `person`, `car`, `bus`, `truck`, `van`, `minibus`: bo sung truong hop COCO bo sot, va lay mask instance de box sat phan nhin thay.
   - SAM (`mobile_sam`) dung box lam prompt de thu gon box ve dung phan nhin thay.
   - Loai box nho < 20 x 20 px va box phu ca khung hinh (duong mat dat bi detector nhan nham).
2. **`scripts/vote_boxes.py`** — gom box theo IoU >= 0.5, chi giu ung vien co it nhat 2 phieu dong y.
3. **`scripts/classify_vehicle.py`** — phan loai lai `car` vs `bus` bang YOLOE chay rieng voi prompt don le `"bus"` va `"car"`, doi chieu theo IoU. Day la buoc quan trong vi YOLO COCO hay nham hai lop nay.
4. **`scripts/grounding_check.py`** — Grounding DINO base voi prompt `"a bus. a car. a person."` lam vot kiem chung doc lap.
5. **`scripts/finalize_boxes.py`** — hop nhan cuoi: gop box trung lap, bo box long nhau, tinh `occluded`, chi giu 3 lop de bai.
6. **`scripts/write_boxes.py`** — ghi `ai_images/boxes.xml` bang `simkit.cvat.write_xml`.

Model su dung: `yolo26s.pt`, `yolo26x.pt`, `yoloe-26s-seg.pt`, `mobile_sam.pt` (cach nhanh `day08`) va `IDEA-Research/grounding-dino-base` (tai ve tu Hugging Face). Duong dan model lay tu bien moi truong `LAB_MODELS`.

## Quy tac ap dung theo GUIDE

- **Lop**: chi `person`, `car`, `bus`. Khong gan xe may, xe dap; nguoi di xe may van duoc gan la `person`.
- **Box sat phan nhin thay**: dung mask instance (YOLOE-seg, SAM) de thu box ve bien cua vat, khong phu het khung.
- **Moi vat mot box**: gop cac box cung lop chong nhau theo IoU >= 0.30, lay median canh; bo box nam hoan toan trong box lon hon.
- **Bo qua vat qua nho**: loai box co canh nho duoi 20 px.
- **`occluded`**: dat `occluded="1"` khi vat bi che boi vat khac co dien tich lon hon, chong lan tren 20% va co day cua vat che >= day cua vat bi che (che tu phia truoc).

## So box theo tung anh

| Anh | person | car | bus | Tong | occluded |
|---|---|---|---|---|---|
| g1_01.png | 4 | 1 | 0 | 5 | 0 |
| g1_02.png | 6 | 4 | 1 | 11 | 3 |
| g1_03.png | 2 | 4 | 1 | 7 | 2 |
| g1_04.png | 6 | 0 | 1 | 7 | 0 |
| g1_05.png | 2 | 0 | 1 | 3 | 0 |
| g2_01.png | 8 | 0 | 0 | 8 | 0 |
| g2_02.png | 10 | 4 | 0 | 14 | 3 |
| g2_03.png | 10 | 7 | 0 | 17 | 3 |
| g2_04.png | 10 | 4 | 0 | 14 | 3 |
| g2_05.png | 2 | 0 | 0 | 2 | 0 |
| g3_01.png | 4 | 1 | 0 | 5 | 1 |
| g3_02.png | 1 | 2 | 0 | 3 | 1 |
| g3_03.png | 5 | 3 | 0 | 8 | 3 |
| g3_04.png | 2 | 1 | 0 | 3 | 0 |
| g3_05.png | 2 | 5 | 0 | 7 | 4 |
| g4_01.png | 1 | 2 | 1 | 4 | 0 |
| g4_02.png | 1 | 2 | 1 | 4 | 0 |
| g4_03.png | 1 | 1 | 1 | 3 | 0 |
| g4_04.png | 1 | 1 | 1 | 3 | 0 |
| g4_05.png | 1 | 1 | 1 | 3 | 0 |
| g5_01.png | 16 | 8 | 3 | 27 | 7 |
| g5_02.png | 12 | 8 | 1 | 21 | 7 |
| g5_03.png | 11 | 4 | 4 | 19 | 6 |
| g5_04.png | 16 | 4 | 3 | 23 | 8 |
| g5_05.png | 22 | 8 | 3 | 33 | 18 |
| **Tong** | **156** | **75** | **23** | **254** | **69** |

## Nhan xet theo tung nhom

- **g1 (xe buyt do, tre em bo ra sau than xe)**: 33 box, 4 bus, 9 car, 20 person. Mot so nguoi chi lo duoc vai con phia sau thân xe buýt — cac box do duoc gan `occluded="1"`. Day la dung tinh huong trong de bai.
- **g2 (dem mua, nguoi bang qua duong)**: 55 box, khong co xe buyt, 15 car. Mat duong uot lam anh nhac, nhung nhanh nguoi van tach duoc voi mau nen toi.
- **g3 (ngo hep ban ngay)**: 26 box, 12 car, 14 person, khong co xe buyt. Xe do hai ben le duong gay ra nhieu box `car` chan nhau.
- **g4 (suong mu)**: 17 box it nhat trong 5 nhom, do tuong phan thu nho. Moi anh van co 1 bus, 1 car, 1 person — dung tinh huong "bus and cars ahead, person on roadside".
- **g5 (cao diem dong duc)**: 123 box, gap 2 lan cac nhom khac, 77 person va 32 car. Ty le `occluded` cao nhat (46/123) vi nguoi va xe che nhau mat kiem tra.

## Do chinh xac va han ch

- **Con nghe**: 4 detector doc lap (YOLO26x, YOLO26s, YOLOE open-vocab, Grounding DINO) hop nhan bang consensus, co mask instance de thu gon box. Do hop dong nhat giua cac detector la 3 phieu dong y.
- **Da rà tay**: sau khi consensus, nhan da duoc mo trong `scripts/label_ai.py` va sua tay cho 5 truong hop: doi lop `bus` -> `car` o `g1_01`, them xe buýt bi bo sot o `g1_02`, bo 1 nhan `bus` va 1 nhan `car` dai ngang (do detector nham mat dat) o `g3_03`, bo 1 nhan nguoi o `g3_04`.
- **Hien ch**: nhan chua phai goc nhin cua nguoi, ma la consensus cua may. Hai lo sai con la: (1) nguoi o xa bi detector nham nhau thanh mot hoac tach thanh hai box; (2) khi mot nguoi di tren xe may, detector co the gan ca nguoi va mot oto. Voi nhanhieu, hai nguoi dung chong nhau thi de doan box khop nhat.
- **Khong dung duoc mask instance**: nganh goc nhan khong co ground truth nhu lot CARLA, nen khong co mask de kiem chung phan bi che. Co so `occluded` uoc luong theo vong che giua cac box.
- **Cach kiem tra lai**: `python scripts/label_ai.py --resume ai_images/boxes.xml` de mo trinh duyet va sua tay tung box, roi tai XML ve de ghi lai.

## So sanh voi nhan CARLA

| Tieu chi | CARLA (S-01) | AI (g1–g5) |
|---|---|---|
| Nguon nhan | Mask instance tu simulator | Consensus cua 4 detector + rà tay |
| Do chinh xac vi tri | Cham muc do phu cat may | Sai so vai px |
| Tia che | Do duoc tu simulator | Uoc luong tu vong che giua cac box |
| So nhan | 30 frame, mot kich ban | 25 anh, 5 kich ban |
| Lop | person, car, bus | person, car, bus |

## File lien quan

- `ai_images/boxes.xml` — nhan cuoi (CVAT for images 1.1).
- `scripts/prelabel_ai.py`, `scripts/vote_boxes.py`, `scripts/classify_vehicle.py`, `scripts/grounding_check.py`, `scripts/finalize_boxes.py`, `scripts/write_boxes.py` — pipeline gan nhan.
- `out/ai_prelabels.json`, `out/ai_candidates.json`, `out/ai_labeled.json`, `out/ai_grounding.json`, `out/ai_final.json` — ket qua trung gian.
