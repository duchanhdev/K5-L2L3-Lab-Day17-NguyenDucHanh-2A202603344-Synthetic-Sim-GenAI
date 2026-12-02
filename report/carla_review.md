# Report review lô ảnh CARLA

Kịch bản của lô: xem [SCENARIO.md](../SCENARIO.md). Mỗi ảnh điền 3 dòng; ảnh thứ hai vẽ [nhãn mô phỏng](../labels_carla/README.md). Cuối file viết tổng kết cho cả lô.

Quy ước đọc số liệu: `mean` là giá trị trung bình 8-bit của ảnh RGB (0–255), `sat` là mức bão hòa trung bình; `bus` là box của xe buýt (instance 1) tính bằng `[x, y, w, h]`; `người` là box người đi bộ chính (instance 3); `vis` là tỉ lệ pixel nhìn thấy của instance. Khoảng cách "10–12 m" trong S-01 được đánh giá qua tỉ lệ chiều cao người (120–160 px ở 960×540, FOV 90° ⇒ người ở ~8–12 m) và tỉ lệ bề ngang xe buýt chiếm khung hình (trung bình ~62%, tức xe buýt ở ~10 m và nằm gần ngang).

## 01. 0043cbf5.png

![0043cbf5.png](../data/class_pack/road/qc/rgb/0043cbf5.png)

![nhãn 0043cbf5.png](../labels_carla/overlay/0043cbf5.png)

- Hiện trạng: mean 93 / sat 20, trời tối kiểu chập tối có nguồn sáng vàng ấm ở bên trái; mưa không thấy vệt nào trên kính, mặt đường hơi ẩm nhưng không có phản chiếu đèn rõ rệt. Xe buýt Fuso Rosa chiếm box (224,73,579,242) ≈ 60% bề ngang khung, nằm gần ngang đường; người đi bộ chính đứng ở (528,208,42,128), cao 128 px ⇒ đúng ~10 m, nằm trong mảng ảnh của xe buýt nhưng hoàn toàn trước mặt xe (chân người 336 > đáy xe buýt 315), vis = 1.0. 16 actor trong bản đồ nhưng mọi xe khác đều bị che hoàn toàn (vis = 0), nên không thấy xe nào ngoài xe buýt. Về S-01: đúng về hình học (xe buýt ~10 m, ngang, có người băng qua), nhưng thiếu mưa thật, thiếu xe cộ và thiếu ca che khuất.
- Nhận xét nhãn: box xe buýt sát thân xe, mask phủ đúng 108.968 px và khớp sạch với viền thân xe; box người cũng sát (42×128, 2.658 px, viền khít tay/chân). Vấn đề là thiếu nhãn cho các xe phía sau: 13 instance `car` có vis = 0 nên không vẽ, nhưng trong ảnh không có xe nào lộ ⇒ không có vật thấy mà thiếu nhãn. Trường hợp này nên giữ nguyên cảnh "người trước xe buýt", không cần lọc nhãn nào.
- Cần cải thiện kịch bản: giữ `bus_distance` 10–12 m và `bus_lateral_angle` ≈ 90°, nhưng đặt người ở khoảng 8 m để tỉ lệ cao người ~150 px; tăng `rain_intensity` từ 42 lên 70–80 để có vệt mưa và phản chiếu ướt trên mặt đường; giữ `max_vehicles` 40 nhưng thêm quy tắc spawn xe ở làn khác để ít nhất 1–2 xe phải lộ (thường xuyên hiện tại che hết sau xe buýt).

## 02. 097fbf54.png

![097fbf54.png](../data/class_pack/road/qc/rgb/097fbf54.png)

![nhãn 097fbf54.png](../labels_carla/overlay/097fbf54.png)

- Hiện trạng: mean 85 / sat 18, tối hơn ảnh 01 và có sương nhẹ làm nhoè đèn đường; mưa vẫn không thấy. Xe buýt chiếm (96,52,659,271) ≈ 69% bề ngang, gần như sát mép trái và tràn ra ngoài khung ⇒ xe buýt đang ở ~9 m hơi lệch, vẫn ngang đường. Người đi bộ ở (620,207,48,145), cao 145 px (≈ 9 m), nằm ở mép phải của xe buýt, chân người 352 > đáy xe 323 nên không bị che, vis = 1.0. Đây là frame có mật độ cao nhất lô (41 actor) nhưng do xe buýt che gần hết tầm nhìn nên người quan sát không thấy giao thông. Về S-01: đúng một nửa — có xe buýt + người băng qua đúng khoảng cách, sai về "mật độ 40 xe/20 người" vì không có xe nào lộ ra.
- Nhận xét nhãn: box xe buýt sát, nhưng do xe tràn khung nên box bị cắt ở mép trái/phải — đây là hệ quả của việc xe quá gần, không phải lỗi gán; mask vẫn khớp 135.233 px. Box người 48×145 khít vật. 40 instance còn lại vis = 0 (che khuất toàn bộ) nên không có nhãn vẽ; không phát hiện vật thấy mà thiếu nhãn. Nên giữ ảnh này làm frame "xe buýt sát xe", nhưng nếu dùng để huấn luyện thì phải chấp nhận bus bị cắt khung.
- Cần cải thiện kịch bản: đẩy xe buýt ra xa nhẹ (12 m) và giữ ngang để box không tràn khung; hạ `fog_density` từ 12 xuống 8–10 vì sương đang làm bạc sáng toàn cảnh; song song bổ sung 1 xe con chạy cùng làn phía trước xe buýt để cảnh có thêm lớp vật thể ngoài xe buýt.

## 03. 1351ff43.png

![1351ff43.png](../data/class_pack/road/qc/rgb/1351ff43.png)

![nhãn 1351ff43.png](../labels_carla/overlay/1351ff43.png)

- Hiện trạng: mean 96 / sat 17, sáng vừa, tông vàng-trắng của đèn đèn đường trội lên. Mưa: không có vệt, mặt đường khô. Xe buýt (133,75,569,240) ≈ 59% khung, ngang đường; người ở (394,210,40,120), cao 120 px (≈ 11 m), trước mặt xe buýt (chân 330 > đáy 315), vis = 1.0. Cảnh gần như trống: chỉ 7 actor trong bản đồ (1 bus + 1 người), xung quanh là cây và vỉa hè trống. Về S-01: sai về mật độ (yêu cầu tối đa 40 xe, 20 người, ở đây không có xe nào), đúng về hình học xe buýt–người.
- Nhận xét nhãn: 2 nhãn vẽ đều sát vật, mask khớp hoàn toàn; không có nhãn nào quá nhỏ để lọc và cũng không có vật thấy mà thiếu nhãn. Vấn đề là dư nhãn: 5 instance `car` còn lại có vis = 0, tuy nhiên nếu chạy lại kịch bản với mật độ cao thì các xe này sẽ lộ ra và cần gán lại — với bộ hiện tại thì ảnh hợp lệ, giữ nguyên.
- Cần cải thiện kịch bản: tăng mật độ (giữ `max_vehicles` 40 nhưng ép tối thiểu 12–15 xe ở các đoạn đường nhìn thấy được), tăng `rain_intensity` 42 → 75, `cloudiness` 66 → 80 và `sun_elevation` −8° → −12° để cảnh đủ chập tối mưa thay vì sáng như chiều.

## 04. 1ec8b76a.png

![1ec8b76a.png](../data/class_pack/road/qc/rgb/1ec8b76a.png)

![nhãn 1ec8b76a.png](../labels_carla/overlay/1ec8b76a.png)

- Hiện trạng: mean 69,5 / sat 16 — tối hẳn, đèn đèn đường tạo vệt sáng nhỏ, phần lớn khung gần đen. Mưa: không thấy vệt, mặt đường hơi ẩm. Xe buýt (175,86,533,230) ≈ 56% khung, vis 0.93; người đi bộ ở (264,200,44,123), cao 123 px (≈ 11 m), ở mép trái xe buýt, hoàn toàn trước xe (chân 323 > 316), vis 1.0. Có một xe con ở bên phải (774,227,129,39) vis 1.0 nhưng rất xa và nhỏ, gần như chỉ thấy đèn hậu. 37 actor trong bản đồ, nhưng chỉ 1 xe lộ được. Về S-01: đúng về bố cục xe buýt + người, sai về ánh sáng (tối quá mức để đọc nhãn/đặc trưng) và sai về mưa.
- Nhận xét nhãn: box và mask sát vật ở cả 3 đối tượng (bus 95.216 px, người 2.560 px, xe 3.487 px). Thiếu nhãn: 36 instance còn lại vis = 0, không thấy vật nào khác ⇒ không có vật thấy mà thiếu nhãn. Xe bên phải 129×39 là box hợp lệ, giữ. Không có nhãn nào cần lọc.
- Cần cải thiện kịch bản: nâng `sun_elevation` từ −8° lên −2° (hoặc bật đèn đường + tăng `exposure`) để ảnh lên sáng từ mean 69 lên ~90–100; tăng `rain_intensity` 42 → 75; thêm xe con chạy ở làn trái để cảnh bớt trống và có lớp vật thể thứ hai.

## 05. 2b359456.png

![2b359456.png](../data/class_pack/road/qc/rgb/2b359456.png)

![nhãn 2b359456.png](../labels_carla/overlay/2b359456.png)

- Hiện trạng: mean 86 / sat 19, khung bị chiếm gần hết bởi xe buýt: box (20,25,713,316) ⇒ 74% bề ngang, từ trên xuống dưới, tràn cả mép trái ⇒ xe buýt ở rất gần (~6–7 m), gần ngang đường. Người đi bộ ở (409,205,46,156), cao 156 px (≈ 8 m), trước mặt xe buýt (chân 361 > 341), vis 1.0. Dưới thân xe buýt lộ ra một mảnh máy/thân xe rất mỏng ở (444,295,77,5) — 55 px, vis 0.01. Mưa không thấy. Về S-01: sai khoảng cách (yêu cầu 10–12 m, ảnh này ~7 m), đúng phần "người băng qua trước xe buýt".
- Nhận xét nhãn: box bus và người sát, mask chuẩn. Nhãn `car` id4 ở (444,295,77,5) chỉ 55 px, vis 0.01 ⇒ là mảnh vỡ của một xe bị xe buýt che gần hết, nên lọc khỏi tập huấn luyện (nhưng nếu giữ thì phải đánh dấu `occluded`). Các instance `car` khác vis = 0, không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: đẩy xe buýt ra 10–12 m (`bus_distance` 12) để không chiếm 74% khung; nếu chủ ý tạo ca "xe che gần hết người", hãy đặt người ở 6–8 m phía sau xe buýt (chân người nằm trong vùng box bus) để thực sự có che khuất thay vì người luôn trước mặt; tăng `rain_intensity` 42 → 70.

## 06. 316d1bd3.png

![316d1bd3.png](../data/class_pack/road/qc/rgb/316d1bd3.png)

![nhãn 316d1bd3.png](../labels_carla/overlay/316d1bd3.png)

- Hiện trạng: mean 71,5 / sat 15, tối, đèn đèn đường nhỏ ở giữa khung, xa đến mức gần như không thấy mặt đường. Mưa: không có vệt; đường không ướt. Xe buýt (180,69,628,255) ≈ 65% khung, ngang đường; người ở (560,208,44,138), cao 138 px (≈ 9–10 m), trước xe buýt (chân 346 > 324), vis 1.0. 12 actor, không có xe nào khác lộ. Về S-01: đúng hình học, sai về ánh sáng, mưa và mật độ.
- Nhận xét nhãn: nhãn sát vật, chỉ có 2 nhãn vẽ; 10 instance còn lại vis = 0. Không có nhãn quá nhỏ cần lọc, không có vật thấy mà thiếu nhãn. Ảnh hợp lệ để giữ nhưng giá trị học thuộc thấp vì thiếu biến thể nhiều vật.
- Cần cải thiện kịch bản: tăng độ sáng toàn cục (`sun_elevation` −8° → 0° hoặc bật đèn đèn đường toàn cảnh) để đưa mean lên ~90; `rain_intensity` 42 → 80 kèm `wetness` cao để có vệt nước và phản chiếu; spawn tối thiểu 2–3 xe ở các làn nhìn thấy được thay vì để 12 actor tự do nằm sau xe buýt.

## 07. 3c3a5540.png

![3c3a5540.png](../data/class_pack/road/qc/rgb/3c3a5540.png)

![nhãn 3c3a5540.png](../labels_carla/overlay/3c3a5540.png)

- Hiện trạng: mean 88,5 / sat 18, sáng vừa, mặt đường có vệt ướt nhẹ phản chiếu đèn. Xe buýt (265,88,554,228) ≈ 58% khung; người ở (500,211,38,119), cao 119 px (≈ 11 m), trước xe buýt (chân 330 > 316), vis 1.0. Ở góc trái có một xe con lớn (0,233,207,71) vis 0.94 nhưng bị cắt bởi mép khung; dưới xe buýt lộ mảnh xe (428,283,82,18) 885 px, vis 0.18. Mưa: có dấu hiệu nhẹ (vệt ở vùng đèn) nhưng chưa rõ. Về S-01: đúng về bố cục, chưa đúng về mưa và còn thiếu ca "người ló ra một nửa sau xe buýt".
- Nhận xét nhãn: 4 nhãn đều bám vật, mask khớp. Cần lọc: `car` id7 (82×18, vis 0.18) là phần thân/roof lộ sau xe buýt — hữu ích cho ca che khuất một phần nên có thể giữ với cờ `occluded`, nhưng box 82×18 thấp quá nên nếu áp quy tắc "bỏ dưới 20×20" thì phải lọc. `car` id12 (0,233,207,71) bị cắt mép trái nhưng vẫn nhận diện được, nên giữ. Không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: tăng `rain_intensity` 42 → 75 và `puddle_wetness` để phản chiếu rõ; đặt người thứ hai ở 6–9 m hơi lệch sang phía xe buýt để tạo ca "chỉ thấy nửa người"; thêm xe ở làn trái để không còn xe bị cắt mép khung (spawn cách mép đường ≥ 3 m).

## 08. 40394169.png

![40394169.png](../data/class_pack/road/qc/rgb/40394169.png)

![nhãn 40394169.png](../labels_carla/overlay/40394169.png)

- Hiện trạng: mean 98 / sat 19, sáng nhất nhóm đầu, đèn vàng ấm chiếu mạnh lên mặt đường — cảm giác đêm nhưng không phải "đêm mưa" mà như chiều sớm. Mưa không thấy vệt, mặt đường hơi bóng. Xe buýt (190,68,606,260) ≈ 63% khung; người ở (272,208,49,138), cao 138 px (≈ 9–10 m), ở sát mép trái xe buýt nhưng hoàn toàn trước mặt (chân 346 > 328), vis 1.0. Dưới đuôi xe buýt lộ mảnh xe (240,286,38,9) 185 px, vis 0.03. 21 actor, chỉ 1 xe lộ. Về S-01: đúng về hình học, sai rõ về thời tiết và mưa.
- Nhận xét nhãn: box bus/người sát; nhãn `car` id2 (38×9, 185 px, vis 0.03) là mảnh vỡ, nên lọc (dưới 20×20 px theo chiều cao). 19 instance `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn. Không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: hạ `sun_elevation` −8° → −15° và `cloudiness` 66 → 85 để cảnh tối thật; `rain_intensity` 42 → 85, `fog_density` 12 → 18 để mưa đêm có chiều sâu; giữ khoảng cách xe buýt 10–12 m nhưng chuyển người sang cực trái sát đuôi xe buýt để tạo tương tác che khuất thật.

## 09. 4cdef839.png

![4cdef839.png](../data/class_pack/road/qc/rgb/4cdef839.png)

![nhãn 4cdef839.png](../labels_carla/overlay/4cdef839.png)

- Hiện trạng: mean 100 / sat 19, khá sáng; phía trên bầu trời tối đen nhưng vùng đường sáng bởi đèn — kiểu tương phản mạnh, mưa vẫn không thấy. Xe buýt (107,52,614,275) ≈ 64% khung, hơi lệch trái, ngang đường; người ở (506,209,43,133), cao 133 px (≈ 10 m), trước xe buýt (chân 342 > 327), vis 1.0. 8 actor, không có xe khác lộ. Về S-01: đúng hình học và khoảng cách, sai về thời tiết và mật độ.
- Nhận xét nhãn: 2 nhãn vẽ sát vật, mask khớp; 6 `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ để lọc. Ảnh sạch nhãn nhưng biến thiếu.
- Cần cải thiện kịch bản: `rain_intensity` 42 → 80, `sun_elevation` −8° → −12°, `fog_density` 12 → 15; tăng mật độ xe lên mức tối thiểu 10–15 xe trong khung nhìn thấy để kiểm chứng yêu cầu "tối đa 40 xe"; bổ sung 1–2 người đi bộ phụ ở vỉa hè để có đa dạng số người.

## 10. 506e3c94.png

![506e3c94.png](../data/class_pack/road/qc/rgb/506e3c94.png)

![nhãn 506e3c94.png](../labels_carla/overlay/506e3c94.png)

- Hiện trạng: mean 68 / sat 15 — khá tối, đèn đèn đường là nguồn sáng chính, nền tối đen. Mưa: không có vệt, mặt đường khô. Xe buýt (122,67,604,255) ≈ 63% khung, ngang; người ở (318,210,45,129), cao 129 px (≈ 10–11 m), trước xe buýt (chân 339 > 322), vis 1.0. Chỉ 5 actor trong bản đồ (bus + người), cảnh gần như trống trơn. Về S-01: sai mật độ (yêu cầu 40 xe/20 người), đúng hình học, sai thời tiết.
- Nhận xét nhãn: nhãn sát vật, 2 nhãn duy nhất, không có nhãn nhỏ, không có vật thấy mà thiếu nhãn. Giữ được nhưng giá trị huấn luyện thấp.
- Cần cải thiện kịch bản: ép `max_vehicles` ≥ 20 và `max_pedestrians` ≥ 10 với điều kiện phải nằm trong frustum nhìn thấy; `rain_intensity` 42 → 80; nâng `sun_elevation` −8° → −3° để không tối quá mức không đọc được nhãn.

## 11. 5b7d2bfe.png

![5b7d2bfe.png](../data/class_pack/road/qc/rgb/5b7d2bfe.png)

![nhãn 5b7d2bfe.png](../labels_carla/overlay/5b7d2bfe.png)

- Hiện trạng: mean 85 / sat 18, sáng vừa, tông xanh lạnh ở nền. Xe buýt (157,78,544,239) ≈ 57% khung; người ở (479,212,38,115), cao 115 px (≈ 11–12 m), trước xe buýt (chân 327 > 317), vis 1.0. Chỉ 3 actor (bus, người, 1 xe vô hình) — trống hoàn toàn. Nền cảnh gần như trùng với 1351ff43 (sai khác trung bình 11,6/255 ở dải trời), tức cùng một vị trí/quan cảnh Town03. Mưa: không thấy. Về S-01: đúng khoảng cách, sai mưa, sai mật độ, và bị trùng nền.
- Nhận xét nhãn: 2 nhãn sát vật, không có nhãn nhỏ, không có vật thấy mà thiếu nhãn. Nhưng do trùng nền với 1351ff43 và 9aa52ae6, ảnh này gần như không bổ sung thông tin mới ⇒ nên lọc ở mức dữ liệu, không phải ở mức nhãn.
- Cần cải thiện kịch bản: đổi seed/spawn point để không lặp lại cùng một đoạn đường (hiện có 3 ảnh gần trùng nền); thêm xe và người phụ; `rain_intensity` 42 → 75; tăng `cloudiness` 66 → 85.

## 12. 6274601d.png

![6274601d.png](../data/class_pack/road/qc/rgb/6274601d.png)

![nhãn 6274601d.png](../labels_carla/overlay/6274601d.png)

- Hiện trạng: mean 100 / sat 20, sáng, đèn chiếu mạnh lên thân xe buýt và vỉa hè. Xe buýt (46,32,680,302) ≈ 71% khung, lệch trái, tràn mép trái; người ở (242,204,52,146), cao 146 px (≈ 9 m), ở mép trái xe buýt nhưng trước mặt (chân 350 > 334), vis 1.0. 36 actor — mật độ cao, tuy nhiên mọi xe đều nằm sau xe buýt nên không thấy giao thông. Mưa: không có vệt rõ. Về S-01: đúng xe buýt ~9–10 m ngang + người băng qua, sai mưa, sai mật độ hữu hình.
- Nhận xét nhãn: box bus/người sát, mask chuẩn; 34 instance còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Lưu ý box bus bị cắt mép trái do xe quá gần — nên đánh dấu "truncated" khi xuất nhãn.
- Cần cải thiện kịch bản: giảm kích thước xe buýt trong khung (đẩy ra 12 m) để không bị cắt; `rain_intensity` 42 → 80 kèm phản chiếu ướt; thêm quy tắc spawn ít nhất 1 xe ở làn đối diện để thấy xe đi ngược chiều.

## 13. 659549ba.png

![659549ba.png](../data/class_pack/road/qc/rgb/659549ba.png)

![nhãn 659549ba.png](../labels_carla/overlay/659549ba.png)

- Hiện trạng: mean 72,4 / sat 15, tối, đèn đèn đường nhỏ. Mưa: không thấy. Xe buýt (242,94,533,216) ≈ 56% khung nhưng thấp hơn và xa hơn (vis 0.99); người ở (513,221,36,113), cao 113 px (≈ 12 m), trước xe buýt (chân 334 > 310), vis 1.0. Bên trái xe buýt có một xe con nhỏ (222,235,23,29) 410 px vis 0.27 — bị xe buýt che phần lớn, chỉ thấy đuôi; dưới xe buýt có mảnh (256,284,80,6) 144 px vis 0.03. 28 actor. Về S-01: đúng hình học nhưng xe buýt hơi xa (~12 m) hơn là 10 m; sai mưa.
- Nhận xét nhãn: box bus/người sát. Nhãn `car` id2 (80×6, vis 0.03) nên lọc. Nhãn `car` id17 (23×29, 410 px, vis 0.27) là ca che khuất đáng giữ nhưng cần bật cờ `occluded` vì mất hơn 2/3 thân. Không có vật thấy mà thiếu nhãn; 26 instance còn lại vis = 0.
- Cần cải thiện kịch bản: dừng xe buýt ở 10–11 m (giảm 1–2 m) và hạ `sun_elevation` xuống −12° để xe buýt chiếm khung lớn hơn; `rain_intensity` 42 → 80; đặt xe con ở làn trái ở khoảng 12–15 m để tạo nhiều mức che khuất khác nhau thay vì toàn mảnh 6 px.

## 14. 6b3f55f3.png

![6b3f55f3.png](../data/class_pack/road/qc/rgb/6b3f55f3.png)

![nhãn 6b3f55f3.png](../labels_carla/overlay/6b3f55f3.png)

- Hiện trạng: mean 72,3 / sat 15, tối vừa, đèn đèn đường vàng ở bên phải. Mưa không thấy. Xe buýt (130,66,615,263) ≈ 64% khung; người ở (354,208,48,140), cao 140 px (≈ 9–10 m), trước xe buýt (chân 348 > 329), vis 1.0. Bên phải có một xe con lớn (779,227,181,59) 7.546 px vis 0.97 — xe đi cùng hướng ở làn phải, đây là lớp vật thể thứ ba hiếm hoi trong lô. 33 actor. Về S-01: đúng về bố cục và có thêm xe, sai về thời tiết/mưa.
- Nhận xét nhãn: cả 3 nhãn đều sát vật (bus 125.734 px, người 3.158 px, xe 7.546 px); 31 instance `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn. Xe phải cách mép khung, box sạch. Không có nhãn cần lọc. Đây là frame "đầy đủ" nhất của lô.
- Cần cải thiện kịch bản: giữ nguyên cấu hình xe buýt 10–12 m; bổ sung thêm 1–2 xe cùng hướng ở ~18–25 m để có chiều sâu giao thông; `rain_intensity` 42 → 80 và `sun_elevation` −8° → −11° để đồng bộ với "đêm mưa".

## 15. 72f550e0.png

![72f550e0.png](../data/class_pack/road/qc/rgb/72f550e0.png)

![nhãn 72f550e0.png](../labels_carla/overlay/72f550e0.png)

- Hiện trạng: mean 85,5 / sat 17, sáng vừa, bầu trời xám sương. Xe buýt (175,86,564,230) ≈ 59% khung; người ở (650,211,38,122), cao 122 px (≈ 11 m), sát mép phải xe buýt nhưng trước mặt (chân 333 > 316), vis 1.0. 43 actor — mật độ cao nhất lô, song mọi xe nằm sau xe buýt, không xe nào lộ. Mưa: không có vệt. Về S-01: đúng hình học, sai mưa, sai về "mật độ 40 xe" vì không quan sát được giao thông.
- Nhận xét nhãn: box bus/người sát, mask chuẩn; 41 instance `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Giữ được nhưng cần thêm xe lộ ở các lô sau.
- Cần cải thiện kịch bản: `rain_intensity` 42 → 85, `fog_density` 12 → 16; thay đổi quy tắc spawn xe để ít nhất 3 xe nằm trong frustum phía trước xe buýt; thêm 1 người đi bộ thứ hai ở vỉa hè để đáp ứng "20 người" một cách nhìn thấy được.

## 16. 8a6f0943.png

![8a6f0943.png](../data/class_pack/road/qc/rgb/8a6f0943.png)

![nhãn 8a6f0943.png](../labels_carla/overlay/8a6f0943.png)

- Hiện trạng: mean 93,3 / sat 21, sáng, tông lạnh. Xe buýt (142,61,629,271) ≈ 65% khung, ngang đường; người chính ở (604,207,48,145), cao 145 px (≈ 9 m), trước xe buýt (chân 352 > 332), vis 1.0. Điểm đáng chú ý: có thêm một người lớn ở mép phải (759,187,53,187) với 6.239 px, vis 1.0 — cao 187 px và đáy 374 > đáy xe buýt 332, tức người này ở rất gần (~6 m) và đứng sát mép phải khung; có thể là người đứng bên vỉa hè. Mưa: không thấy vệt. Về S-01: đúng hình học, có bổ sung người thứ hai như S-01 cho phép, sai mưa.
- Nhận xét nhãn: 3 nhãn đều sát vật và mask khớp; người thứ hai bị cắt nhẹ ở mép phải nhưng vẫn đủ nhận diện (nên giữ, đánh dấu truncated). 6 instance `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn. Không có nhãn cần lọc.
- Cần cải thiện kịch bản: giữ xe buýt ~10 m; đưa người thứ hai ra 9–12 m và vào khung hẳn (không sát mép ảnh) để nhãn không bị cắt; `rain_intensity` 42 → 80; thêm 1–2 xe con ở 15–20 m để lấp khoảng trống bên phải.

## 17. 8ebd5b5d.png

![8ebd5b5d.png](../data/class_pack/road/qc/rgb/8ebd5b5d.png)

![nhãn 8ebd5b5d.png](../labels_carla/overlay/8ebd5b5d.png)

- Hiện trạng: mean 86,3 / sat 17, sáng vừa; mặt đường phản chiếu đèn khá rõ (vệt ướt dài). Xe buýt (139,39,656,298) ≈ 68% khung và rất cao trong khung (y=39), nghĩa là xe buýt ở sát camera hơn (~7–8 m) và che gần hết cảnh; người ở (278,206,53,148), cao 148 px (≈ 9 m), ở mép trái, trước mặt (chân 354 > 337), vis 1.0. Chỉ 3 actor — không có xe nào khác, không có người nào khác. Về S-01: sai khoảng cách xe buýt (quá gần) và sai mưa, đúng phần người băng qua trước xe buýt.
- Nhận xét nhãn: 2 nhãn sát vật, mask chuẩn, không có nhãn nhỏ, không có vật thấy mà thiếu nhãn. Do cảnh gần như chỉ có xe buýt, ảnh có giá trị như ca "xe buýt áp sát" nhưng thiếu đa dạng.
- Cần cải thiện kịch bản: đẩy xe buýt ra 12 m (box hiện ~68% khung, nên mục tiêu ~55–60%); `rain_intensity` 42 → 75 để khớp với vệt ướt đang có; tăng mật độ để không trống; hạ `sun_elevation` −8° → −12° để đồng bộ "đêm".

## 18. 96ed17c4.png

![96ed17c4.png](../data/class_pack/road/qc/rgb/96ed17c4.png)

![nhãn 96ed17c4.png](../labels_carla/overlay/96ed17c4.png)

- Hiện trạng: mean 94,2 / sat 19,7, sáng nhất nhóm giữa, xe buýt phản sáng rõ; mưa: vệt nước nhẹ trên mặt đường. Xe buýt (102,46,726,292) ≈ 76% khung — lớn nhất lô, gần như chiếm hết cảnh, ở ~7 m; người ở (530,205,52,163), cao 163 px (≈ 8 m), trước xe buýt (chân 368 > 338), vis 1.0. 28 actor, không xe nào lộ. Về S-01: sai khoảng cách 10–12 m, đúng phần người băng qua trước xe buýt.
- Nhận xét nhãn: 2 nhãn sát vật; 26 instance `car` vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Không có lỗi nhãn, nhưng ảnh thiếu biến thể.
- Cần cải thiện kịch bản: `bus_distance` 10–12 m (đưa xe buýt ra xa để box ~60% khung); `rain_intensity` 42 → 85; thêm xe ở làn trái và người phụ để phá màn hình "một xe buýt + một người" lặp lại.

## 19. 9aa52ae6.png

![9aa52ae6.png](../data/class_pack/road/qc/rgb/9aa52ae6.png)

![nhãn 9aa52ae6.png](../labels_carla/overlay/9aa52ae6.png)

- Hiện trạng: mean 71 / sat 16, tối, đèn đèn đường vàng nhỏ. Mưa: không có vệt. Xe buýt (215,80,582,237) ≈ 61% khung; người ở (501,210,27,126), cao 126 px (≈ 10–11 m) nhưng bề ngang chỉ 27 px — người đang quay nghiêng/đứng hơi nghiêng nên box hẹp, vẫn trước xe buýt (chân 336 > 317), vis 1.0. 6 actor, trống. Nền gần trùng 1351ff43 (12,7) và 5b7d2bfe (13,9) ⇒ cùng đoạn đường Town03. Về S-01: đúng hình học, sai mưa, sai mật độ, trùng nền.
- Nhận xét nhãn: box người hẹp 27×126 nhưng sát vật (2.306 px, mask khớp); box bus sát; 4 `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Vì nền trùng, nên lọc ảnh này khỏi tập (mức dữ liệu), giữ 1 trong 3 ảnh cùng nền.
- Cần cải thiện kịch bản: đổi seed/điểm spawn để loại bỏ việc lặp nền (3 ảnh gần trùng trong 30); `rain_intensity` 42 → 75; thêm xe và người phụ; giữ khoảng cách xe buýt 10–12 m nhưng đổi góc xe buýt sang 60–75° so với chính diện để có dạng góc nhìn khác.

## 20. a126bc19.png

![a126bc19.png](../data/class_pack/road/qc/rgb/a126bc19.png)

![nhãn a126bc19.png](../labels_carla/overlay/a126bc19.png)

- Hiện trạng: mean 88,2 / sat 21 (bão hòa cao nhất nhóm), đèn đèn đường vàng ấm, mưa: có dấu hiệu ở vùng đèn nhưng không thấy vệt rõ; mặt đường hơi ẩm. Xe buýt (150,63,594,258) ≈ 62% khung; người ở (583,209,41,128), cao 128 px (≈ 10–11 m), trước xe buýt (chân 337 > 321), vis 1.0. 16 actor, không xe nào lộ. Về S-01: đúng hình học và khoảng cách, sai về mưa và mật độ.
- Nhận xét nhãn: 2 nhãn sát vật; 14 `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Nhãn sạch, giữ được.
- Cần cải thiện kịch bản: `rain_intensity` 42 → 80 và tăng hiệu ứng giọt mưa trên kính chắn; `sun_elevation` −8° → −12°; thêm 1 xe con ở làn phải ở 18–25 m để cảnh có chiều sâu và kiểm chứng yêu cầu "xe chạy tự do".

## 21. a3cc7d29.png

![a3cc7d29.png](../data/class_pack/road/qc/rgb/a3cc7d29.png)

![nhãn a3cc7d29.png](../labels_carla/overlay/a3cc7d29.png)

- Hiện trạng: mean 92,4 / sat 18, sáng vừa, mưa: không có vệt. Xe buýt (161,60,687,271) ≈ 72% khung, tràn mép phải; người ở (255,206,54,154), cao 154 px (≈ 8–9 m), trước xe buýt (chân 360 > 331), vis 1.0. Bên trái có một xe con lớn (49,234,129,77) 6.502 px nhưng vis chỉ 0.58 ⇒ bị cạnh xe buýt cắt mất ~42% thân; dưới xe buýt có mảnh vụn (307,294,6,2) 9 px. Chỉ 5 actor. Về S-01: đúng hình học, sai mưa và mật độ.
- Nhận xét nhãn: nhãn `car` id2 (6×2, 9 px, vis 0.00) là nhiễu thuần — phải lọc. Nhãn `car` id4 (129×77, vis 0.58) là ca che khuất ở mức trung bình: nên giữ và bật cờ `occluded`; box bus và người sát vật. Không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: thay vì để xe bị cắt cụt, đặt xe con ở 12–18 m lệch làn để che khuất vừa phải (vis 0.5–0.8) và vẫn trong khung; `rain_intensity` 42 → 80; tăng mật độ và thêm người phụ.

## 22. aa16401a.png

![aa16401a.png](../data/class_pack/road/qc/rgb/aa16401a.png)

![nhãn aa16401a.png](../labels_carla/overlay/aa16401a.png)

- Hiện trạng: mean 67,8 / sat 17,5, tối nhóm giữa, đèn đèn đường hẹp; mưa không thấy. Xe buýt (230,74,552,249) ≈ 58% khung nhưng vis chỉ 0.86 — thấp nhất lô, nghĩa là một phần thân xe (khoảng 14%) bị cắt bởi khung hoặc bị xe khác che; người ở (574,208,44,137), cao 137 px (≈ 9–10 m), trước xe buýt (chân 345 > 323), vis 1.0. 21 actor, không xe nào lộ. Về S-01: đúng hình học, sai mưa; bus bị cắt là điểm lệch so với mong muốn "xe buýt ngang chặn tầm nhìn".
- Nhận xét nhãn: box bus (230,74,552,249) không phủ hết phần thân xe đang bị cắt ⇒ box chỉ bám phần nhìn thấy, đúng quy tắc, nhưng cần đánh dấu `truncated`; mask 108.245 px khớp. Box người sát. 19 `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn. Không có nhãn nhỏ.
- Cần cải thiện kịch bản: đẩy xe buýt ra 11–12 m và căn giữa ngang để toàn bộ xe nằm trong khung (vis > 0.95); `rain_intensity` 42 → 85; tăng sáng (`sun_elevation` −8° → −4°) vì mean 68 quá tối cho ảnh đêm.

## 23. b5167bd2.png

![b5167bd2.png](../data/class_pack/road/qc/rgb/b5167bd2.png)

![nhãn b5167bd2.png](../labels_carla/overlay/b5167bd2.png)

- Hiện trạng: mean 110,4 / sat 28 — sáng nhất toàn lô, bầu trời còn xanh xám và mặt đường sáng như ban ngày; hoàn toàn không có cảm giác "đêm mưa". Mưa: không vệt. Xe buýt (159,51,683,282) ≈ 71% khung; người ở (485,206,49,153), cao 153 px (≈ 8–9 m), trước xe buýt (chân 359 > 333), vis 1.0. Chỉ 3 actor, trống trơn. Về S-01: sai rõ nhất về thời điểm (chập tối/đêm), đúng hình học xe buýt + người.
- Nhận xét nhãn: 2 nhãn sát vật, mask khớp; 1 `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Nhãn không có lỗi — vấn đề là nội dung ảnh, không phải nhãn.
- Cần cải thiện kịch bản: hạ `sun_elevation` từ −8° xuống −18° (hoặc giữ −8° nhưng ép exposure thấp và bật đèn đèn đường) để ảnh rõ là đêm; `cloudiness` 66 → 90, `rain_intensity` 42 → 90; thêm xe + người phụ.

## 24. ba18d40f.png

![ba18d40f.png](../data/class_pack/road/qc/rgb/ba18d40f.png)

![nhãn ba18d40f.png](../labels_carla/overlay/ba18d40f.png)

- Hiện trạng: mean 49,1 / sat 12, vùng đường chỉ ~19 — gần như đen, chỉ còn vệt đèn và vài đốm sáng trên trời; ảnh gần như không đọc được. Mưa: không thấy. Xe buýt (109,59,628,274) ≈ 65% khung nhưng vis chỉ 0.66 — thấp nhất lô, phần lớn thân xe chìm vào bóng tối (mask chỉ tính 89.018 px so với ~150.000 px khi xe sáng); người ở (304,207,53,150), cao 150 px (≈ 9 m), trước xe buýt (chân 357 > 333), vis 1.0. 3 actor. Về S-01: đúng về hình học, sai về chất lượng ánh sáng (quá tối để dùng) và sai mưa.
- Nhận xét nhãn: box/box vẫn bám vật (bus 89.018 px, người 3.769 px) vì CARLA dùng instance mask không phụ thuộc độ sáng — đây là điểm tốt. Nhưng với người quan sát, vùng quanh bị tối nên box người rất khó kiểm chứng thủ công ⇒ ảnh nên loại ở mức dữ liệu, không phải vì nhãn sai. Không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: cấu hình cảnh này đang bị thiếu đèn: bật đèn đèn đường của Town03 và tăng `exposure`/`gamma`, kéo mean về ≥ 80; nếu vẫn muốn giữ "đêm rất tối" thì đặt `sun_elevation` −12° và tăng `fog_density` 12 → 20 để có sương tạo độ tương phản thay vì bóng đen; `rain_intensity` 42 → 80.

## 25. cac46a37.png

![cac46a37.png](../data/class_pack/road/qc/rgb/cac46a37.png)

![nhãn cac46a37.png](../labels_carla/overlay/cac46a37.png)

- Hiện trạng: mean 40,0 / sat 4,9 — tối nhất lô và gần như mất màu, ảnh gần như đen với vài đốm sáng (p99 = 102). Mưa: không thấy. Xe buýt (145,69,547,248) ≈ 57% khung; người ở (538,211,33,117), cao 117 px (≈ 11 m), trước xe buýt (chân 328 > 317), vis 1.0. Bên phải có một xe con (664,235,57,36) 1.334 px vis 0.46 — bị che một nửa, còn lọt đèn hậu. Dưới xe buýt có mảnh vụn (294,283,3,3) 7 px. 17 actor. Về S-01: sai về ánh sáng và mưa, đúng về hình học.
- Nhận xét nhãn: nhãn `car` id2 (3×3, 7 px) phải lọc hoàn toàn; nhãn `car` id6 (57×36, vis 0.46) là ca che khuất ở mức vừa — nên giữ kèm cờ `occluded`. Box bus/người sát vật. Không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: tăng độ sáng tối thiểu 2.5× (bật đèn đèn đường + `sun_elevation` −5°) vì mean 40 không dùng được cho huấn luyện; `rain_intensity` 42 → 85 và `fog_density` 12 → 18 để có chiều sâu; giữ xe ở làn phải ở ~18–22 m để có ca che khuất nửa người/xe như S-01 yêu cầu.

## 26. d5f2d73a.png

![d5f2d73a.png](../data/class_pack/road/qc/rgb/d5f2d73a.png)

![nhãn d5f2d73a.png](../labels_carla/overlay/d5f2d73a.png)

- Hiện trạng: mean 94,9 / sat 22,1, sáng và nhiều màu nhất nhóm, đèn đèn đường vàng. Mưa: không có vệt rõ. Xe buýt (211,52,654,279) ≈ 68% khung; người ở (482,209,48,146), cao 146 px (≈ 9–10 m), trước xe buýt (chân 355 > 331), vis 1.0. Bên trái có một mảnh xe rất nhỏ (113,230,9,4) 27 px; 7 actor. Về S-01: đúng hình học, sai mưa, thiếu giao thông.
- Nhận xét nhãn: box bus/người sát. Nhãn `car` id4 (9×4, 27 px) có `visibility` ghi là 1.0 nhưng chỉ 27 px và 9×4 — mâu thuẫn dữ liệu, phải lọc (dưới 20×20 px theo cả hai chiều). Không có vật thấy mà thiếu nhãn; 5 instance `car` khác vis = 0.
- Cần cải thiện kịch bản: bổ sung xe ở khoảng 15–20 m để có vật thể đủ lớn thay vì mảnh 9 px; `rain_intensity` 42 → 80; `sun_elevation` −8° → −13° cho đồng bộ "đêm mưa"; kiểm tra lại cách tính `visibility` (đang cho 1.0 với 27 px) vì sẽ ảnh hưởng ngưỡng lọc.

## 27. dc597ecd.png

![dc597ecd.png](../data/class_pack/road/qc/rgb/dc597ecd.png)

![nhãn dc597ecd.png](../labels_carla/overlay/dc597ecd.png)

- Hiện trạng: mean 30,7 / sat 5,9 — tối kỷ lục, gần như toàn đen (p99 = 132), chỉ vừa nhận ra thân xe buýt và bóng người. Mưa: không thấy. Xe buýt (342,78,492,243) ≈ 51% khung, nhưng hẹp và lệch phải, vis 0.80 — cho thấy xe vừa bị cắt vừa chìm trong tối; người ở (383,209,29,131), cao 131 px nhưng bề ngang chỉ 29 px, vis 1.0, hoàn toàn trước xe buýt (chân 340 > 321). 14 actor. Về S-01: đúng về hình học, sai hoàn toàn về ánh sáng và thời tiết.
- Nhận xét nhãn: box bus và người sát vật (mask 93.615 / 2.601 px), không có nhãn nhỏ, không có vật thấy mà thiếu nhãn. Nhưng do ảnh gần như đen, không thể kiểm chứng nhãn bằng mắt ⇒ nên loại ảnh này ở mức dữ liệu (trước khi dùng để đánh giá độ sát của box).
- Cần cải thiện kịch bản: đặt mức sáng tối thiểu (mean ≥ 80) bằng cách bật đèn đèn đường và nâng `sun_elevation` lên −4°; nếu giữ tối thì phải tăng `fog_density` 12 → 22 và thêm đèn pha/đèn đường để tạo tương phản thay vì bóng đen; `rain_intensity` 42 → 85; căn xe buýt giữa khung (hiện lệch sang phải, cắt trái).

## 28. e04b23dc.png

![e04b23dc.png](../data/class_pack/road/qc/rgb/e04b23dc.png)

![nhãn e04b23dc.png](../labels_carla/overlay/e04b23dc.png)

- Hiện trạng: mean 93,5 / sat 19,5, sáng vừa, mưa: vệt nước/loáng nhẹ trên mặt đường. Xe buýt (97,61,670,274) ≈ 70% khung; người chính ở (665,206,53,152), cao 152 px (≈ 9 m), trước xe buýt (chân 358 > 335), vis 1.0. Có thêm người thứ hai ở mép phải (904,207,40,92) 2.046 px vis 1.0 — cao 92 px (rất xa, ~15 m) nhưng bị cắt bởi mép phải khung (x+w = 944 > 960). 38 actor. Về S-01: đúng hình học, có người phụ như yêu cầu, nhưng người phụ bị cắt khung và mưa vẫn yếu.
- Nhận xét nhãn: 3 nhãn sát vật; nhãn người thứ hai bị cắt mép phải — nên giữ nhưng đánh dấu `truncated`; 36 instance `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ.
- Cần cải thiện kịch bản: đưa người phụ vào trong khung (lùi camera target hoặc đặt người ở 12–14 m và lệch trái) để không bị cắt; `rain_intensity` 42 → 85 để khớp "đêm mưa"; tăng mật độ xe hiển thị để 38 actor không toàn bị che sau xe buýt.

## 29. e2d4c819.png

![e2d4c819.png](../data/class_pack/road/qc/rgb/e2d4c819.png)

![nhãn e2d4c819.png](../labels_carla/overlay/e2d4c819.png)

- Hiện trạng: mean 84,4 / sat 14,5 — bão hòa thấp nhất lô, ảnh xám xịt, kiểu sương mù hơn là mưa đêm; mưa: không có vệt. Xe buýt (227,75,598,245) ≈ 62% khung; người ở (404,209,40,131), cao 131 px (≈ 10 m), trước xe buýt (chân 340 > 320), vis 1.0. 12 actor, không xe nào lộ. Về S-01: đúng hình học, sai về thời tiết (thiếu mưa, thiếu màu) và mật độ.
- Nhận xét nhãn: 2 nhãn sát vật, mask khớp; 10 `car` vis = 0, không có vật thấy mà thiếu nhãn; không có nhãn nhỏ. Nhãn sạch.
- Cần cải thiện kịch bản: tăng `rain_intensity` 42 → 90 và `cloudiness` 66 → 85 để có mưa rõ thay vì xám nhạt; giảm `fog_density` 12 → 8 (sương đang làm mất tương phản màu); `sun_elevation` −8° → −13°; thêm xe ở 15–20 m.

## 30. f49a4e3a.png

![f49a4e3a.png](../data/class_pack/road/qc/rgb/f49a4e3a.png)

![nhãn f49a4e3a.png](../labels_carla/overlay/f49a4e3a.png)

- Hiện trạng: mean 83,6 / sat 16,3, sáng vừa, đèn vàng ấm; mưa: vệt ướt nhẹ trên mặt đường. Xe buýt (275,89,539,226) ≈ 56% khung — nhỏ nhất lô ⇒ xa nhất (~13 m, hơi quá 10–12 m); người ở (599,211,38,117), cao 117 px (≈ 11–12 m), trước xe buýt (chân 328 > 315), vis 1.0. Dưới đuôi xe buýt lộ mảng xe (295,278,81,11) 428 px vis 0.09. 37 actor, không xe nào khác lộ. Về S-01: đúng hình học nhưng xe buýt hơi xa; sai về mưa và mật độ hữu hình.
- Nhận xét nhãn: box bus/người sát vật; nhãn `car` id2 (81×11, 428 px, vis 0.09) là mảnh thân/roof lộ sau xe buýt — dưới ngưỡng 20 px chiều cao nên lọc, hoặc giữ với cờ `occluded` nếu muốn có ca "xe bị che". 35 instance `car` còn lại vis = 0, không có vật thấy mà thiếu nhãn.
- Cần cải thiện kịch bản: đưa xe buýt về 10–11 m (giảm ~1,5 m) và hạ `sun_elevation` −8° → −13°; `rain_intensity` 42 → 85; thêm 1–2 xe ở 15–20 m để có lớp vật thể thứ hai và thêm 1 người ở vỉa hè để tăng đa dạng người.

## Tổng kết cả lô

- **3 vấn đề lặp lại nhiều nhất**
  1. **Mưa trong S-01 không tồn tại trên ảnh.** Với `rain_intensity = 42`, không ảnh nào trong 30 ảnh có vệt mưa trên kính hay hạt mưa; mặt đường chỉ "hơi ẩm" ở vài frame (`1351ff43`, `3c3a5540`, `96ed17c4`, `f49a4e3a`) và không có phản chiếu đèn đặc trưng của đêm mưa. Đây là sai lệch lớn nhất so với kịch bản: 30/30 ảnh không thể hiện được "mưa".
  2. **Cân bằng sáng quá rộng, một nửa lô quá tối và cảnh không mưa.** `dc597ecd` (mean 30,7), `cac46a37` (40,0), `ba18d40f` (49,1) gần như đen, không đọc được nhãn bằng mắt; ngược lại `b5167bd2` (110,4) sáng như ban ngày. Trung bình lô ~85 nhưng biên độ 30→110 cho thấy mức sáng không được kiểm soát giữa các frame, còn thiếu một quy tắc "ngưỡng sáng tối thiểu/tối đa" cho cảnh đêm.
  3. **Bố cục lặp lại: đúng một xe buýt + đúng một người đứng trước xe buýt, và mọi xe khác đều bị che.** Ở cả 30 frame, người chính (`instance_id 3`) đều có `vis = 1.0` và chân người luôn thấp hơn đáy xe buýt (người luôn đứng *trước mặt* xe buýt, không bao giờ bị che); 30/30 frame không có ca "người bị xe buýt che một phần" mà S-01 yêu cầu. Thêm vào đó, 3 ảnh (`1351ff43`, `5b7d2bfe`, `9aa52ae6`) có gần như cùng một nền Town03 (sai khác trung bình 11–14/255) và 4 ảnh có cùng cấu trúc "xe buýt toàn khung + người ở giữa". Mật độ `max_vehicles 40` có trong bản đồ nhưng không thấy được: ở 20/30 frame số instance `car` khác 0 đều `vis = 0`.
- **Tình huống còn thiếu**
  - Ca che khuất đúng nghĩa: người đi bộ đứng *sau* xe buýt, chỉ lộ đầu/ vai; và ca nửa người (đã ló ra nửa thân). Hiện có 0 frame.
  - Mưa thực sự: giọt mưa trên kính, vệt mưa, mặt đường ướt có phản chiếu đèn/đèn pha, tăng tương phản ở xa; và mưa nặng hơn khi đứng dưới đèn đường.
  - Đa dạng người: cả 30 frame dùng cùng một mẫu người lớn (chiều cao 113–163 px, tỉ lệ 27–54 px bề ngang) — không có trẻ em, người lớn tuổi, người cầm ô/dù (trời mưa mà không ai cầm ô), không có người đứng bên xe buýt, không có người chạy.
  - Giao thông: thiếu xe con ở làn đối diện, xe chạy cùng hướng ở 15–25 m, xe đứng đèn pha, xe ở vỉa hè; cũng thiếu tình huống xe buýt đang chạy (đèn pha, đèn đuôi) thay vì đứng yên.
  - Thiếu kiểu hình khiến nhãn khó: xe buýt cắt khung (hiện có ở `2b359456`, `6274601d`, `a3cc7d29`, `96ed17c4`, `e04b23dc`), người/xe bị cắt mép ảnh, người bị che bởi cột đèn, xe buýt ở góc nghiêng 45–60° thay vì ngang thuần.
  - Thiếu cảnh sáng hơn: cần thêm dải "đêm nhưng đủ sáng để đọc" để cân bằng với các frame gần đen.
- **Đề xuất kịch bản cho lần chạy sau**
  - `rain_intensity`: 42 → **80–90**; `cloudiness`: 66 → **85**; `fog_density`: 12 → **18–22** (để sương tạo chiều sâu thay vì làm xám); `sun_elevation`: −8° → **−12° đến −15°** cho phần lớn frame, kèm một tập nhỏ (~10% frame) ở −3° để có dải sáng; thêm `wetness`/`road_specular` để mặt đường phản chiếu đèn. Yêu cầu thêm một bước kiểm tra sau render: `mean(ảnh) ≥ 80` và `sat ≥ 12`, loại ảnh có mean < 60.
  - `bus_distance`: giữ **10–12 m** (đẩy các frame đang chiếm >70% khung ra xa); `bus_angle`: đa dạng 60°–110° thay vì gần như luôn 90°; thêm biến thể đặt xe buýt dọc theo làn để có cảnh không chặn tầm nhìn (đối chứng âm).
  - Người đi bộ: bổ sung quy tắc 3 vị trí — (a) trước xe buýt như hiện tại, (b) **sau đuôi xe buýt, chỉ lộ đầu** (khoảng 6–8 m phía xe buýt), (c) **lộ nửa thân** khi đi ngang sát cạnh xe. Dùng bộ nhân vật đa dạng (`walker.pedestrian.*` nhiều mẫu, có trẻ em `child` và người cầm ô), thêm "người cầm ô" khi mưa nặng.
  - Mật độ: `max_vehicles` 40 → **giữ**, nhưng thêm ràng buộc spawn: ít nhất **3 xe nằm trong khung nhìn thấy** (1 cùng hướng 15–25 m, 1 đối chiều, 1 đứng đèn pha bên lề); `max_pedestrians` 20 → **giữ**, ít nhất 2 người trong khung (1 chính + 1 vỉa hè).
  - Đa dạng nền: đổi seed/spawn point để không có 3 ảnh cùng nền; chấp nhận rằng lô 30 ảnh nên phủ ≥ 6 vị trí khác nhau trên Town03 (đo bằng trung bình dải trời khác nhau ≥ 15/255).
  - Quy tắc lọc nhãn chuẩn hoá: bỏ mọi instance có `w < 20` **hoặc** `h < 20` **hoặc** `visible_pixels < 150` (loại `2b359456` id4, `40394169` id2, `659549ba` id2, `a3cc7d29` id2, `cac46a37` id2, `d5f2d73a` id4, `f49a4e3a` id2); giữ và gắn `occluded` cho các ca vis 0.25–0.7 (`3c3a5540` id7, `a3cc7d29` id4, `cac46a37` id6, `659549ba` id17); sửa trường `visibility` của `d5f2d73a` id4 (ghi 1.0 cho 27 px) và kiểm tra lại công thức.
  - Quy tắc xuất nhãn: đánh dấu `truncated` cho bus bị cắt (`2b359456`, `6274601d`, `96ed17c4`, `a3cc7d29`, `e04b23dc` id29, `6274601d`) để không tính vào lỗi độ sát box.
