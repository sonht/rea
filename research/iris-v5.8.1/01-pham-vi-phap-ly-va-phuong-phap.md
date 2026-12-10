# 01. Phạm vi pháp lý, phản biện yêu cầu và phương pháp

## 1. Căn cứ pháp lý đã kiểm tra

| # | Nguồn | Nội dung liên quan | Bằng chứng |
|---|---|---|---|
| 1 | Bộ cài MSI – bảng `Control`, hộp thoại `WelcomeForm` | Chỉ có câu cảnh báo bản quyền mặc định của Visual Studio Setup (“This computer program is protected by copyright law…”). **Không có EULA nhúng trong MSI.** | E-001 |
| 2 | *Terms and conditions for downloading* (trang đầu Iris User Reference Manual V5.5.0S1, DIMDI – nay là BfArM) | § 1: Iris (gồm giao diện và mọi CSDL) là “other official publication” theo § 5(2) Luật Bản quyền Đức (UrhG), được quyền sử dụng với điều kiện **không sửa đổi (§ 62 UrhG)** và **trích dẫn nguồn (§ 63 UrhG)**; **không được chuyển cho bên thứ ba** ở định dạng đã nhận, toàn bộ hay trích đoạn; **không được sản xuất/bán sản phẩm giá trị gia tăng “derived from the format”**. § 2: **“Reverse engineering is not permitted.”** § 3: giới hạn trách nhiệm. § 4: nội dung ICD-10-WHO thuộc WHO, cần thỏa thuận với WHO. | E-002 |
| 3 | BfArM – FAQ Iris | “The download and the use of the Iris software is free, there are no licences. Except: You have to accept the download condition at the time of the download.” | E-003 |
| 4 | BfArM – trang Iris downloads | Bản điều khoản hiện hành là PDF riêng (ngày 01/12/2025). **Không tải được từ môi trường phân tích** (mạng chặn bfarm.de) → cần người dùng tự đọc và lưu kèm hồ sơ. | E-004 |
| 5 | Siêu dữ liệu tệp | `Muse291.dll`: CompanyName “Statistisches Bundesamt”, “Copyright © Destatis 2018” → MUSE là tác phẩm của Destatis (Cơ quan Thống kê Liên bang Đức), phân phối qua Iris Institute. | E-010 |

### Kết luận pháp lý (không thay thế tư vấn luật)

1. **Phân tích ngược mã (decompile/disassemble `Iris.exe`, `Muse291.dll`), giải mã bảng MUSE `.DES`,
   vá/patch hay gỡ bảo vệ** đều thuộc “reverse engineering” mà điều khoản cấm. Ngoại lệ dịch ngược vì
   mục đích tương thích (Điều 6 Chỉ thị 2009/24/EC, § 69e UrhG) có điều kiện hẹp (chỉ phần cần cho tương
   thích, khi thông tin chưa sẵn có) và việc áp dụng cho một “ấn phẩm chính thức” cần ý kiến luật sư.
   Luật SHTT Việt Nam cũng không cho phép bỏ qua điều kiện hợp đồng một cách mặc nhiên.
   → **Không thực hiện.** Muốn mở rộng, cần **văn bản cho phép của Iris Institute (iris-institute@bfarm.de)**.
2. **Được làm** (sử dụng thông thường, không phải dịch ngược):
   - liệt kê nội dung bộ cài (giống thao tác cài đặt), băm SHA-256, đọc thông tin phiên bản tệp (như hộp
     thoại Properties của Windows);
   - đọc tệp cấu hình văn bản, tệp giao diện `.properties` (được BfArM phát hành công khai mục *Interfaces*
     để dịch), lược đồ XSD trao đổi, tiêu đề cột của CSV;
   - mở CSDL Access `Iris-Tables`/`Iris-Certificates` để xem **lược đồ** (người dùng được hướng dẫn tự bảo
     trì Dictionary/Standardisation – Manual chương 8);
   - **chạy Iris như người dùng** trên dữ liệu thử để quan sát đầu vào/đầu ra (hộp đen) – đây là nền tảng
     của kiểm thử golden master.
3. **Không được công bố**: bản sao CSDL, bảng quyết định, tệp nhị phân, nội dung ICD-10 của WHO. Repo này
   công khai nên chỉ chứa lược đồ, thống kê tổng hợp và ví dụ tự soạn.
4. **Sản phẩm mới**: cần thận trọng với điều khoản “added-value products derived from the format”. Hệ thống
   mới phải được xây từ **quy tắc WHO công khai** và **bảng quyết định có nguồn hợp pháp riêng**, không chuyển
   đổi trực tiếp tệp của Iris. Việc dùng ICD-10 trong sản phẩm cần thỏa thuận với WHO (Bộ Y tế Việt Nam có
   bản dịch ICD-10 chính thức – cần xác nhận phạm vi quyền).

## 2. Phản biện và chuẩn hóa yêu cầu ban đầu

| Yêu cầu gốc | Vấn đề | Chuẩn hóa |
|---|---|---|
| “Kết hợp phân tích tĩnh, động, disassembly, decompilation” | Trái điều khoản § 2. Ngoài ra không cần thiết: logic nghiệp vụ cốt lõi là quy tắc WHO công khai + dữ liệu bảng. | Thay bằng: (a) phân tích hiện vật không phải mã; (b) **phân tích hành vi hộp đen** có kiểm soát; (c) đặc tả từ chuẩn WHO/NCHS. Ghi rõ là giới hạn có chủ đích. |
| “Call graph, control flow graph” | Chỉ có được từ dịch ngược. | Thay bằng **đồ thị pipeline nghiệp vụ** (bước xử lý, điều kiện rẽ nhánh quan sát được qua nhật ký) – [03](03-kien-truc-va-so-do.md). |
| “Tái dựng phiên bản có chức năng tương đương” | “Tương đương” chưa được định nghĩa đo lường được. | Định nghĩa tương đương theo **đầu ra**: UCOD, mã nhiều nguyên nhân, main injury, trạng thái reject; ngưỡng chấp nhận ở [08](08-kiem-thu-tuong-duong.md). |
| Thiếu đối tượng phiên bản | Bộ cài tên Y2021S2 nhưng chứa bảng Y2021S3/SR30. | Cố định “đối tượng tham chiếu” = đúng bộ tệp đã băm ở [02](02-khao-sat-he-thong.md); mọi kết quả golden master gắn phiên bản này. |
| Thiếu quản trị dữ liệu cá nhân | Giấy chứng tử là dữ liệu sức khỏe nhạy cảm (Luật Bảo vệ dữ liệu cá nhân 2025 và văn bản hướng dẫn; Nghị định 13/2023/NĐ-CP trước đó – cần pháp chế Bộ đối chiếu văn bản hiện hành). | Kiểm thử chỉ dùng dữ liệu tổng hợp/ẩn danh; quy định ở [08](08-kiem-thu-tuong-duong.md) §6. |
| Thiếu yêu cầu chuyển đổi ICD-11 | Iris 6 đã chuyển sang ICD-11 (2025–2026). | Thiết kế bộ máy độc lập với phân loại (ICD-10 trước, ICD-11 là phần mở rộng) – [07](07-de-xuat-tai-dung.md). |
| Thiếu tiêu chuẩn an toàn lâm sàng/thống kê | Sai UCOD làm lệch thống kê tử vong quốc gia. | Bổ sung tiêu chí nghiệm thu so với mã hóa thủ công bởi chuyên gia, không chỉ so với Iris. |

## 3. Lựa chọn công cụ từ hai repository

| Repository | Bản chất | Khả năng liên quan | Quyết định |
|---|---|---|---|
| `sonht/rea` (fork của REA – Reverse Engineer Anything) | MCP/CLI phân tích ngược; có `inspect_managed_artifact` cho assembly .NET, `open_binary`/`inspect_artifact` cho kiểm kê gói, nguyên tắc phân biệt quan sát–suy luận–chưa biết | Phù hợp kỹ thuật cho .NET (Iris là .NET Framework 4.5.2) | **Không chạy trên mã Iris** do § 2. Áp dụng **phương pháp luận bằng chứng** của REA (Evidence, phân biệt observation/derivation/inference/unknown – AGENTS.md) cho tài liệu này. Nơi lưu bộ tài liệu (`research/`). |
| `sonht/ghidra` (fork của NSA Ghidra) | Disassembler/decompiler đa kiến trúc | Ít giá trị với .NET (Ghidra không phải công cụ tối ưu cho CIL) và bị cấm bởi § 2 | **Không dùng** với Iris. Có thể dùng hợp pháp để kiểm tra chính hệ thống mới (ví dụ xác nhận bản build không chứa mã/dữ liệu Iris). |
| Skill `mortality-coding-rule-extraction` | Chuyển tài liệu quy tắc mã hóa tử vong thành Rule Inventory, gold case | Phù hợp trực tiếp cho [05](05-dac-ta-nghiep-vu.md) và [golden-master](golden-master/) | **Dùng** quy ước mã quy tắc, mã ICD không dấu chấm, thuật ngữ “nguyên nhân tử vong nền”. |
| Công cụ dùng thực tế | `msitools` (msiinfo/msiextract), `mdbtools`, `pefile` (chỉ đọc VERSIONINFO), `sqlite3`, `pdftotext` | Kiểm kê hiện vật, lược đồ CSDL | Dùng; mọi thao tác chỉ đọc, trên bản sao. |

## 4. Phương pháp (quy trình 6 bước)

```mermaid
flowchart LR
  A[1. Kiểm kê bộ cài<br/>msiinfo/msiextract, SHA-256] --> B[2. Hiện vật không phải mã<br/>config, .properties, XSD, CSV, lược đồ MDB]
  B --> C[3. Tài liệu công khai<br/>Iris Manual 5.8.1, ISTAT, WHO ICD-10 Tập 2, NCHS 2a]
  C --> D["4. Đặc tả + giả thuyết<br/>gắn E-xxx, KC / SL / CXĐ"]
  D --> E[5. Kiểm thử hộp đen Iris<br/>VM Windows cô lập, batch CLI]
  E --> F[6. Golden master + differential<br/>xác nhận/loại bỏ giả thuyết]
  F -->|giả thuyết sai| D
```

Bước 5–6 **chưa thực hiện** trong đợt này: môi trường phân tích là Linux không có Windows/.NET Framework
và Jet OLEDB. Quy trình chạy trong VM (Parallels trên máy Mac của người dùng hoặc máy Windows cô lập)
được viết sẵn ở [08](08-kiem-thu-tuong-duong.md) §4.

## 5. Ranh giới clean-room

- **Nhóm A (nghiên cứu)**: viết đặc tả từ hiện vật cho phép + tài liệu công khai + kết quả hộp đen. Được
  xem Iris đang chạy.
- **Nhóm B (phát triển)**: chỉ đọc đặc tả này, chuẩn WHO và bảng quyết định hợp pháp. **Không** truy cập
  bộ cài, CSDL hay nhật ký thô của Iris.
- Kênh trao đổi A→B là tài liệu có kiểm duyệt; câu hỏi B→A ghi nhật ký.
- Golden master (đầu vào tự soạn + đầu ra Iris) được phép chuyển cho B vì là **quan sát hành vi**, không
  chứa mã hay bảng của Iris. Đầu ra chỉ gồm mã ICD và trạng thái.
