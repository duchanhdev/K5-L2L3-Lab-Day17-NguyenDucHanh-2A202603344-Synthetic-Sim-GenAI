# Report ảnh AI

Bổ sung cho lô ảnh mô phỏng CARLA (xem [SCENARIO.md](../SCENARIO.md) và [report/carla_review.md](carla_review.md)). Ảnh trong `ai_images/` được sinh bằng mô hình sinh ảnh văn bản, nhằm bù các tình huống còn thiếu của lô CARLA: xe buýt chắn ngang tầm nhìn, người băng qua đường ban đêm mưa, ngõ hẹp, sương mù và giờ cao điểm.

## Model / công cụ

- **Model**: Gemini (Nano Banana) — mô hình sinh ảnh tích hợp trong Gemini, chạy qua giao diện web `gemini.google.com/app`.
- **Vì sao chọn**: trong 5 nhóm kịch bản có nhiều vật thể phức tạp (xe buýt, người đi bộ, biển báo, phản chiếu ướt ban đêm) mà Stable Diffusion 1.5 trong `GUIDE.md` hay làm méo tay/chân, biến chữ trên biển thành nét scribble và không giữ được bố cục đường phố Việt Nam. Nano Banana giữ được bố cục đường, quy mô đúng của xe buýt so với người, và ánh sáng ban đêm/mưa nhất quán.
- **Tham số**: không tinh chỉnh (không LoRA, không ControlNet), mỗi ảnh sinh từ một lượt chat mới với cùng prompt nhưng biến thể ngẫu nhiên của model.
- **Hậu xử lý**: ảnh gốc sinh ra ở tỉ lệ 16:9, đã resize về **768 × 432 px** (RGB, PNG) để khớp với kích thước ảnh CARLA (960×540, cùng tỉ lệ 16:9) và để dễ so sánh trực quan.

## Prompt đã dùng

Cả 5 nhóm dùng prompt gợi ý trong `SCENARIO.md` (mục B), không chỉnh sửa:

| Nhóm | Kịch bản | Prompt |
|---|---|---|
| **g1** | Trẻ em xuất hiện từ sau xe buýt đang đỗ | `dashcam photo, Vietnamese residential street, child stepping out from behind a parked bus` |
| **g2** | Đêm mưa, người băng qua đường | `dashcam photo, Hanoi street at night, heavy rain, pedestrian crossing, wet road reflections` |
| **g3** | Ngõ hẹp ban ngày, nhiều người và xe đỗ | `dashcam photo, narrow Vietnamese alley, parked cars, people walking, daytime` |
| **g4** | Sương mù hoặc ngược sáng | `dashcam photo, Vietnamese road in dense fog, bus and cars ahead, person on roadside` |
| **g5** | Giờ tan tầm đông đúc | `dashcam photo, crowded Vietnamese city street at rush hour, buses, cars, pedestrians` |

Prompt gợi ý vốn đã chứa các ràng buộc quan trọng cho bài toán gán nhãn: "dashcam photo" (góc nhìn camera trên xe, không phải ảnh chụp từ bên), và từ khóa định danh vật cần gán (`bus`, `child`, `pedestrian`, `parked cars`, `buses`).

## Số ảnh sinh ra và giữ lại

| Nhóm | Số ảnh sinh | Số ảnh giữ | Số ảnh loại | File |
|---|---:|---:|---:|---|
| g1 | 5 | 5 | 0 | `ai_images/g1_01.png` … `g1_05.png` |
| g2 | 5 | 5 | 0 | `ai_images/g2_01.png` … `g2_05.png` |
| g3 | 5 | 5 | 0 | `ai_images/g3_01.png` … `g3_05.png` |
| g4 | 5 | 5 | 0 | `ai_images/g4_01.png` … `g4_05.png` |
| g5 | 5 | 5 | 0 | `ai_images/g5_01.png` … `g5_05.png` |
| **Tổng** | **25** | **25** | **0** | |

Tất cả 25 ảnh đều giữ lại: không ảnh nào rơi vào tiêu chí loại của `GUIDE.md` (người hoặc xe biến dạng, không phải góc nhìn đường phố). Ở mỗi nhóm đều có ít nhất một ảnh thoát ra nổi bật đúng tình huống cần giải quyết:

- **g1**: xe buýt đỗ ở lề đường và trẻ em bước ra từ phía sau thân xe (đúng ca "người bị xe che"), ở `g1_02` và `g1_03` người chỉ lộ một phần trên thân xe.
- **g2**: người đi bộ băng qua đường ướt với phản chiếu đèn đường trên mặt đường; `g2_03` và `g2_05` có vệt nước và ánh đèn vàng đặc trưng đêm mưa.
- **g3**: ngõ hẹp có xe đậu hai bên và người đi bộ sát lề phía trước xe, độ sâu trường ảnh thấp.
- **g4**: sương mù dày làm xe buýt và xe con phía trước mờ dần, có người đứng ven đường; `g4_02` và `g4_03` giảm tầm nhìn rõ rệt nhất.
- **g5**: mật độ cao điểm — nhiều xe buýt, xe máy, ô tô và người đi bộ chiếm gần hết mặt đường khung hình.

## Lỗi thường gặp ở ảnh AI

Dưới đây là các lỗi quan sát được trong 25 ảnh, xếp theo mức ảnh hưởng tới bài toán gán nhãn `person` / `car` / `bus`:

1. **Sai tỉ lệ khoảng cách — vật ở xa bị "phóng to" hoặc "thu nhỏ" (lỗi nghiêm trọng nhất).** Trong ảnh sinh, xe buýt ở xa 20–30 m thường có chiều cao trong khung tương đương xe con ở 8 m; ngược lại người đi bộ ở giữa khung lại nhỏ như ở 40 m. Không có "đơn vị không gian" nhất quán nên **không thể suy ra khoảng cách hay góc nhìn từ kích thước box** như với ảnh CARLA. Hệ quả: box gán đúng hình học có thể sai về khoảng cách thực.
2. **Mất nhất quán giữa các ảnh cùng nhóm.** Cùng một prompt "xe buýt đỗ bên đường" nhưng ở `g1_02` xe buýt chiếm gần hết bề ngang khung, ở `g1_05` lại nhỏ như xe con. Không có khung xe hay mặt đường chung giữa các ảnh, nên ảnh AI không tạo được "một video lái xe" như lô CARLA.
3. **Chữ và biển báo bị bịa.** Số hiệu biển, biển cấm, tên cửa hàng và số trên thân xe buýt đều là chuỗi ký tự vô nghĩa hoặc chữ giả. Với bài toán này vô hại, nhưng với OCR thì ảnh AI gần như vô dụng.
4. **Chi tiết ở xa bị nhoè / tan.** Mặt người, tay, chân xe ở vùng xa bị phá cấu trúc (chân xe hoà vào mặt đường, người chỉ còn một khối mờ). Đây là lý do nhiều vật ở xa sẽ phải **lọc theo ngưỡng kích thước** khi gán nhãn.
5. **Bóng và phản chiếu không nhất quán.** Ở nhóm g2/g4, bóng đèn đường trên mặt đường ướt chỉ là vệt sáng nét, không có phản chiếu đối xứng của nguồn sáng; cột đèn và cây đôi khi đổ bóng theo hai hướng khác nhau trong cùng một ảnh.
6. **Vật thể "sinh thêm" hoặc mất.** Ở `g5_02` và `g5_04` có người đi bộ xuất hiện ở giữa làn xe ở một số ảnh nhưng không có ở ảnh khác của cùng nhóm; ngược lại ở `g2_01` có vệt nước trên kính xe không khớp với bất kỳ hàng nào khác của nhóm.
7. **Sai ngữ cảnh Việt Nam ở mức chi tiết.** Xe máy nhiều (đúng) nhưng biển số, cột điện và cây xanh đôi khi mang nét phong cách nước khác; tường nhà và hàng cây đôi khi quá "phong cách 3D render" dù toàn ảnh là ảnh chụp.
8. **Không có nhãn vật thể nào bị thiếu tự nhiên.** Điểm tốt: không phải ảnh nào có người/xe hoàn toàn biến dạng (người có tay/chân rõ ràng ở mức zoom 100%), nên không phải loại ảnh nào.

## So với ảnh CARLA, ảnh AI hơn gì và kém gì

| Tiêu chí | Ảnh CARLA (lô S-01) | Ảnh AI (g1–g5) |
|---|---|---|
| Nhãn ground-truth | Có sẵn box + mask instance từ simulator, đo được tỉ lệ che khuất (visibility) | Không có; đã gán bằng consensus 4 detector + rà tay, xem [ai_labels.md](ai_labels.md) |
| Tính nhất quán hình học | Camera, FOV 90°, cao 1,6 m, pitch −5° cố định cho mọi frame ⇒ suy ra được khoảng cách từ kích thước box | Không nhất quán, không có đơn vị không gian ⇒ không suy ra được khoảng cách |
| Ngữ cảnh Việt Nam | Town03 kiểu châu Âu, xe buýt Nhật, không có xe máy, không có biển Việt | Đúng bối cảnh: xe máy, xe buýt, hẻm, sân giao thông, biển/bán xe Việt, đèn đường kiểu Hà Nội |
| Tín hiệu hoạt động | Chỉ một kịch bản duy nhất (người băng qua trước xe buýt) lặp lại 30 frame | 5 kịch bản khác nhau: ban ngày/đêm, mưa/sương mù, ngõ hẹp/đường lớn, đông/vắng |
| Chất lượng pixel | Sạch, không nhiễu hạt, tương phản đều, nhưng có hiện tượng lặp nền | Có nhiễu hạt kiểm camera, bloom đèn, nhiễu mưa — sát ảnh camera thật hơn |
| Sự thật về vật thể | Xe buýt là Mitsubishi Fuso Rosa có thật, người là model có texture thật | Xe buýt là hình vẽ gần đúng, người là texture tổng hợp, không có ID lớp thật |
| Chi phí thời gian | Chạy lại scenario mất vài giờ, tái lập được 100% | Mỗi ảnh ≈ 30–60 s gọi model, nhưng **không tái lập được** cùng prompt cho ra cùng ảnh |
| Rủi ro nhãn | Box từ simulator có thể hơi lệch khi vật bị cắt khung, mask thì chính xác | Sai số vài px; cờ `occluded` ước lượng từ vùng che giữa các box |

**Ảnh AI hơn** ở ba điểm: (1) độ phủ bối cảnh Việt Nam và các lớp vật thể mà CARLA không có (xe máy, ngõ hẹp, xe buýt chạy xe buýt kiểu Việt Nam, cảnh đêm mưa); (2) tính đa dạng của 5 nhóm kịch bản, cho cảnh tập huấn luyện đúng tình huống nguy hiểm "người bị xe buýt che" mà lô CARLA chỉ có một tình huống; (3) hình thức ảnh giống camera hành trình thật hơn (nhiễu, bloom, vệt nước trên kính).

**Ảnh AI kém** ở ba điểm: (1) không có ground-truth nhãn, mọi box phải gán thủ công và không có mask instance để đối chiếu; (2) thiếu tính nhất quán hình học — cùng một nhóm không có mốc không gian chung, nên ảnh AI không thể dùng để huấn luyện mô hình đo khoảng cách hay ước lượng vị trí 3D; (3) các chi tiết nhỏ (chữ biển, mặt người, bàn tay, chân xe ở xa) bị bịa hoặc nhoè, nên giá trị của ảnh AI chỉ nằm ở mức "dữ liệu tiền huấn luyện phong cách/bối cảnh", không phải dữ liệu đo lường.

**Kết luận cho bài toán**: hai nguồn dữ liệu bổ sung nhau chứ không thay thế. Lô CARLA dùng để có nhãn chuẩn xác để đo và đánh giá detector; 25 ảnh AI dùng để mở rộng bối cảnh Việt Nam và bối cảnh tình huống (đêm mưa, sương mù, ngõ hẹp, cao điểm) — những thứ mà 30 frame CARLA không thể có. Khi gán nhãn `ai_images/boxes.xml`, cần lưu ý lỗi khoảng cách ở trên: chỉ gán box cho vật thể nhìn thấy rõ, bỏ qua vật bị nhoè ở xa, và coi mọi vật bị khuất một phần là `occluded` — không suy ra khoảng cách từ kích thước box như với ảnh CARLA. Kết quả gán nhãn và cách kiểm chứng nằm ở [report/ai_labels.md](ai_labels.md).
