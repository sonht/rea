# 09. Kế hoạch triển khai

Giả định nguồn lực: 1 trưởng nhóm kỹ thuật, 2–3 lập trình viên (nhóm B), 2 chuyên gia mã hóa tử vong
(nhóm A + hội đồng), 1 kiểm thử viên, tư vấn pháp chế. Thời lượng ước lượng, cần hiệu chỉnh khi lập dự án.

## Tổng quan giai đoạn

```mermaid
gantt
  dateFormat YYYY-MM-DD
  title Lộ trình tái dựng (ước lượng)
  section Nền tảng
  M0 Pháp lý & nguồn tri thức        :m0, 2027-01-04, 6w
  M1 Golden master từ Iris (VM)      :m1, after m0, 4w
  section Lõi
  M2 Bộ chọn UCOD chế độ mã           :m2, after m1, 10w
  M3 Kiểm tra hợp lệ & main injury    :m3, after m1, 6w
  section Tiếng Việt
  M4 Chuẩn hóa + từ điển tiếng Việt   :m4, after m3, 10w
  section Sản phẩm
  M5 Dịch vụ, giao diện, batch, liên thông :m5, after m2, 10w
  M6 Thí điểm song song               :m6, after m5, 12w
  M7 Bàn giao & vận hành               :m7, after m6, 4w
```

## Chi tiết mốc

| Mốc | Công việc | Sản phẩm bàn giao | Tiêu chí nghiệm thu |
|---|---|---|---|
| **M0** Pháp lý & nguồn tri thức | Đọc điều khoản BfArM hiện hành (PDF 01/12/2025); gửi thư Iris Institute xin (a) xác nhận phạm vi phân tích hộp đen, (b) quyền dùng bảng quyết định/bản PDF multicausal rules; xác nhận thỏa thuận ICD-10 với WHO; quyết định nguồn bảng | Hồ sơ pháp lý; quyết định nguồn tri thức (ADR) | Có văn bản trả lời hoặc quyết định của lãnh đạo; rủi ro pháp lý được chấp nhận bằng văn bản |
| **M1** Golden master | Dựng VM; chạy 27 ca L0; giải 7 giả thuyết H-01…H-07; sinh ≥ 150 ca L1 và ≥ 10 000 ca L3; thu golden master | `cases.json` đã điền `iris_observed`; `iris-L3.jsonl` có phiên bản; báo cáo cập nhật [05](05-dac-ta-nghiep-vu.md) (nâng/hạ mức tin cậy) | Mọi ca L0 có kết quả Iris; ≥ 5/7 giả thuyết chuyển [KC]; SHA-256 tệp Iris không đổi sau chạy |
| **M2** Bộ chọn UCOD | Cài GP, R1–R3, A–F, created codes, kiểm tra UC-use; rule trace; nạp gói tri thức | Thư viện lõi + tài liệu API + bộ kiểm thử | L0/L1 Cao đạt 100 %; L3 chế độ mã đạt ngưỡng §5 [08](08-kiem-thu-tuong-duong.md); bao phủ nhánh ≥ 90 % |
| **M3** Kiểm tra & main injury | DE, INT, SUB, CON, MI, REJ | Module validation + main injury | Ca DE/CON/MI/REJ đạt; đồng thuận trạng thái ≥ 98 % |
| **M4** Tiếng Việt | Bộ chuẩn hóa tiếng Việt (dấu, viết tắt, liên từ “và/kèm/do/sau”), từ điển ≥ 5 000 mục có duyệt, công cụ biên tập từ điển | Gói từ điển v1; công cụ biên tập; báo cáo tỷ lệ mã hóa tự động | ≥ 85 % cụm văn bản mã hóa tự động trên tập thử; độ chính xác mã ≥ 95 % (chuyên gia chấm mẫu 1 000) |
| **M5** Sản phẩm | REST API, web, CLI tương thích, nhập/xuất XML IrisExchange & FHIR, RBAC, audit, thống kê lô | Bản phát hành RC, tài liệu vận hành | Kiểm thử chức năng theo [06](06-danh-muc-chuc-nang.md) đạt; đánh giá ATTT; hiệu năng ≥ 200 giấy/giây/nhân |
| **M6** Thí điểm | Chạy song song Iris và hệ thống mới tại 1–2 tỉnh; hội đồng phân xử khác biệt | Báo cáo tương đương L5; danh mục khác biệt D1–D5 | Ngưỡng L5 đạt; 100 % khác biệt được phân loại; không D1 mức nghiêm trọng mở |
| **M7** Bàn giao | Đào tạo, quy trình cập nhật gói tri thức hằng năm, chuyển giao vận hành | Tài liệu đào tạo, SOP, hợp đồng bảo trì | Nghiệm thu của Cục |

## Đường găng và phụ thuộc

1. **M0 quyết định toàn bộ**: không có nguồn bảng quyết định hợp pháp thì M2 chỉ đạt tương đương ở phạm vi
   bảng tự xây. Phương án dự phòng: ưu tiên 50 nhóm UCOD chiếm ~90 % tử vong VN.
2. **M1 cần máy Windows** chạy được .NET Framework 4.5.2 + Jet OLEDB 4.0 (Iris 32-bit).
3. M4 cần dữ liệu giấy chứng tử tiếng Việt ẩn danh có phê duyệt.

## Rủi ro dự án

| Rủi ro | Xác suất | Tác động | Biện pháp |
|---|---|---|---|
| Iris Institute không cho phép dùng bảng | TB | Cao | Tự xây bảng + đo tương đương trên phạm vi được phủ |
| Iris không chạy trên Windows ARM (Parallels/Mac) | TB | TB | Dùng máy x86 hoặc VM x86 ở trung tâm dữ liệu |
| Định nghĩa ngưỡng tương đương gây tranh cãi | TB | TB | Hội đồng chuyên môn duyệt §5 trước M2 |
| Đội phát triển tiếp xúc tài sản Iris (vi phạm clean-room) | Thấp | Cao | Phân quyền kho, nhật ký truy cập, cam kết bằng văn bản |
