# Nghiên cứu tái dựng Iris V5.8.1-Y2021S2 theo phương pháp clean-room

> Bộ tài liệu tiếng Việt phục vụ khôi phục tri thức nghiệp vụ, logic chọn nguyên nhân tử vong nền
> (underlying cause of death, UCOD) và hành vi của phần mềm Iris/MUSE, để một nhóm độc lập xây
> dựng hệ thống mới có chức năng tương đương **mà không dùng mã nguồn, mã dịch ngược hay dữ liệu
> độc quyền của Iris**.

| Thuộc tính | Giá trị |
|---|---|
| Đối tượng nghiên cứu | Iris 5.8.1 (FileVersion 5.8.1.14907) + MUSE 2.9.1 (`Muse291.dll`) + bảng quyết định `specV2021SR30` |
| Nguồn cung cấp | Bộ cài `Iris-V5.8.1-Y2021S2.msi` (SHA-256 `069f4a80…1616a97`) và release notes Y2021S2 (SHA-256 `3692d078…b62b508f36a`) |
| Ngày phân tích | 10/12/2026 |
| Phương pháp | Kiểm kê bộ cài + đọc tài liệu công khai + phân tích dữ liệu/cấu hình dành cho người dùng + thiết kế kiểm thử hộp đen. **Không dịch ngược mã.** |
| Trạng thái | Bản 0.1 – đặc tả nền tảng; phần MUSE cần bổ sung bằng kiểm thử hộp đen trên máy Windows (xem [08](08-kiem-thu-tuong-duong.md)) |

## Điều quan trọng nhất cần biết trước khi đọc

1. **Điều khoản tải về Iris do BfArM/DIMDI ban hành ghi rõ: “§ 2 Modifications – Reverse engineering
   is not permitted.”** Vì vậy bộ tài liệu này **không** decompile `Iris.exe` hay `Muse291.dll`, **không**
   giải mã tệp `specV2021SR30-Muse.csv.DES`, không chạy Ghidra/REA/ILSpy trên mã Iris. Lý do, phạm vi
   được làm và cách xin phép mở rộng phạm vi nằm ở [01](01-pham-vi-phap-ly-va-phuong-phap.md).
2. Logic chọn UCOD của Iris **không nằm trong mã riêng của Iris** mà là các quy tắc công khai của WHO
   (ICD-10 Tập 2, mục 4.1–4.2) cộng với bảng quyết định (decision tables) kiểu ACME. Do đó con đường
   clean-room hợp lệ là: **cài đặt lại quy tắc WHO + một bộ máy đọc bảng quyết định, rồi kiểm chứng
   tương đương bằng chạy Iris như người dùng bình thường (hộp đen)**.
3. Bảng quyết định MUSE được phân phối ở dạng mã hóa. Hệ thống mới phải coi bảng quyết định là
   **dữ liệu nạp ngoài, có phiên bản**, nguồn hợp pháp (xin Iris Institute/WHO hoặc tự xây theo
   ICD-10 Tập 2) – xem [07](07-de-xuat-tai-dung.md) mục 4.

## Mục lục

| Tệp | Nội dung | Ứng với yêu cầu |
|---|---|---|
| [01-pham-vi-phap-ly-va-phuong-phap.md](01-pham-vi-phap-ly-va-phuong-phap.md) | Phạm vi pháp lý, phản biện và chuẩn hóa yêu cầu, lựa chọn công cụ (REA, Ghidra), phương pháp | Mở đầu, 2, 9 |
| [02-khao-sat-he-thong.md](02-khao-sat-he-thong.md) | Công nghệ, thành phần, định dạng tệp, thư viện, CSDL, giao tiếp | 1 |
| [03-kien-truc-va-so-do.md](03-kien-truc-va-so-do.md) | Sơ đồ kiến trúc, thành phần, triển khai, luồng dữ liệu, pipeline, trạng thái, ERD | 4 |
| [04-mo-hinh-du-lieu.md](04-mo-hinh-du-lieu.md) | Lược đồ CSDL Tables/Certificates, XSD trao đổi, định dạng CSV, tham số cấu hình | 1, 4, 5 |
| [05-dac-ta-nghiep-vu.md](05-dac-ta-nghiep-vu.md) | Đặc tả nghiệp vụ và quy tắc (có mã quy tắc, bằng chứng, độ tin cậy, cách kiểm chứng) | 3, 6, 9 |
| [06-danh-muc-chuc-nang.md](06-danh-muc-chuc-nang.md) | Danh mục chức năng, màn hình, đầu vào/đầu ra, hành vi thường và ngoại lệ | 5 |
| [07-de-xuat-tai-dung.md](07-de-xuat-tai-dung.md) | Kiến trúc, công nghệ, mô hình dữ liệu đề xuất cho hệ thống mới | 7 |
| [08-kiem-thu-tuong-duong.md](08-kiem-thu-tuong-duong.md) | Golden master, differential, hồi quy, chỉ số chấp nhận, quy trình chạy Iris trong VM | 8 |
| [09-ke-hoach-trien-khai.md](09-ke-hoach-trien-khai.md) | Giai đoạn, mốc, sản phẩm, tiêu chí nghiệm thu, rủi ro | 10 |
| [10-so-dang-ky-bang-chung.md](10-so-dang-ky-bang-chung.md) | Sổ đăng ký bằng chứng (E-xxx) và thang độ tin cậy | 9 |
| [golden-master/](golden-master/) | Bộ ca kiểm thử mẫu (JSON) và công cụ so sánh kết quả Iris ⇄ hệ thống mới | 8 |

## Quy ước ghi bằng chứng (áp dụng toàn bộ tài liệu)

| Nhãn | Ý nghĩa |
|---|---|
| **[KC] Đã kiểm chứng** | Quan sát trực tiếp trong hiện vật (tệp, bảng, cấu hình, chuỗi giao diện) hoặc văn bản chính thức; có mã bằng chứng E-xxx. |
| **[SL] Suy luận có căn cứ** | Rút ra từ ≥ 2 bằng chứng độc lập hoặc từ quy tắc WHO công khai; chưa quan sát được hành vi Iris trực tiếp. |
| **[CXĐ] Chưa xác định** | Chưa có bằng chứng đủ; ghi giả thuyết và cách kiểm chứng. Không được cài đặt như sự thật. |

Mức tin cậy: **Cao / Trung bình / Thấp**. Chi tiết ở [10](10-so-dang-ky-bang-chung.md).

## Những gì KHÔNG có trong repo này (cố ý)

- Không có tệp nhị phân, CSDL, bảng quyết định hay tệp cấu hình gốc của Iris (điều khoản cấm chuyển cho
  bên thứ ba; repo này công khai).
- Không có nội dung danh mục ICD-10 của WHO (tên mã) ngoài việc dẫn mã để minh họa.
- Không có mật khẩu bảo trì / quyền người dùng đã mã hóa trong `Iris.exe.config` (đã lược bỏ).
- Không có mã giả (pseudo-code) do decompiler sinh ra.
