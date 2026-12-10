# 08. Kiểm chứng tính tương đương: golden master, differential, hồi quy

## 1. Định nghĩa “tương đương”

Hệ thống mới **S** tương đương Iris **I** (đối tượng tham chiếu ở [02](02-khao-sat-he-thong.md) §1) trên
tập giấy chứng tử **D** khi, với cùng đầu vào và cùng năm mã hóa, các trường OUT ([06](06-danh-muc-chuc-nang.md) §4)
thỏa ngưỡng ở §5. Tương đương **không** đòi giống văn bản giải thích, thứ tự nội bộ hay giao diện.

Có **hai trục** đánh giá, không được gộp:

| Trục | So sánh | Mục đích |
|---|---|---|
| Tương đương hành vi | S ⇄ I | Thay thế Iris không làm gãy chuỗi số liệu |
| Tính đúng chuyên môn | S ⇄ chuyên gia (và I ⇄ chuyên gia) | Phát hiện cả lỗi của Iris; Iris không phải chân lý tuyệt đối |

## 2. Cấp độ bộ kiểm thử

| Cấp | Tên | Quy mô | Nguồn đầu vào | Kỳ vọng | Khi chạy |
|---|---|---|---|---|---|
| L0 | Smoke | 27 ca ([golden-master/cases.json](golden-master/cases.json)) | Tự soạn | Chuyên gia + Iris quan sát | Mỗi commit |
| L1 | Theo quy tắc | ≥ 1 ca dương + 1 ca âm cho **mỗi** mã quy tắc ở [05](05-dac-ta-nghiep-vu.md) (~150 ca) | Tự soạn theo ICD-10 Tập 2 | Chuyên gia; Iris quan sát | Mỗi commit |
| L2 | Hồi quy phiên bản | Ca từ release notes (GM-RN-*), mở rộng cho mỗi lần cập nhật bảng | Release notes | Iris phiên bản trước/sau | Mỗi gói tri thức mới |
| L3 | Corpus | 10 000–50 000 giấy | Tổng hợp có phân bố giống thực tế VN + mẫu ẩn danh có phê duyệt | **Iris quan sát (golden master)** | Hằng đêm |
| L4 | Biến đổi (metamorphic) | Sinh tự động | Biến đổi ca L1/L3 | Quan hệ bất biến (§3.3) | Hằng tuần |
| L5 | Song song thực tế | 1–3 tháng dữ liệu một tỉnh | Dữ liệu vận hành | Iris + mã hóa viên | Thí điểm |

## 3. Thiết kế dữ liệu kiểm thử

### 3.1 Phủ quy tắc (L1)
Ma trận *quy tắc × vị trí × số dòng*: mỗi quy tắc GP, R1, R2, R3, A–F được thử ở vị trí cùng dòng, dòng
dưới Phần I, Phần II; có/không khoảng thời gian; tuổi biên (0 ngày, 28 ngày, 1 tuổi, 15, 49, 100+); hai giới.

### 3.2 Corpus tổng hợp (L3)
- Lấy phân bố 3 ký tự UCOD và số dòng/giấy từ thống kê tử vong VN đã công bố (không dùng dữ liệu cá nhân).
- Sinh chuỗi nhân quả hợp lý bằng bộ sinh có kiểm soát; chèn tỷ lệ đã biết các tình trạng ill-defined,
  trivial, mã ngoại sinh, mã thai sản, mã chu sinh để chắc chắn phủ các nhánh reject.
- Hai chế độ: **mã** (đo bộ chọn UCOD tách biệt) và **văn bản tiếng Anh** (đo cả mã hóa văn bản Iris; chỉ
  để đối chiếu hành vi, vì hệ thống mới dùng từ điển tiếng Việt).

### 3.3 Quan hệ biến đổi đề xuất (L4) – **phải xác nhận trên Iris trước khi dùng làm oracle**
| MR | Biến đổi | Kỳ vọng |
|---|---|---|
| MR-01 | Đổi `CertificateKey`, tên, địa chỉ | OUT không đổi |
| MR-02 | Thêm dòng trống giữa các dòng Phần I | Cần xác nhận (WHO coi dòng trống không phá chuỗi?) |
| MR-03 | Thêm tình trạng trivial vào Phần II | UC không đổi (trừ khi trivial là nguyên nhân) |
| MR-04 | Hoán vị mã trong Phần II | UC không đổi ở đa số ca – ghi nhận ngoại lệ |
| MR-05 | Đổi năm mã hóa trong cùng hiệu lực bảng | OUT không đổi |

## 4. Quy trình thu golden master từ Iris (hộp đen, trong sandbox)

```mermaid
sequenceDiagram
  participant H as Máy chủ (harness gm.py)
  participant V as VM Windows cô lập (không mạng)
  participant I as Iris 5.8.1
  H->>H: gm.py to-xml cases.json -> gm.xml (đã kiểm hợp lệ theo IrisExchange.xsd)
  H->>V: chép gm.xml qua thư mục chia sẻ chỉ-đọc
  V->>I: File > Import (tạo lô GM_<ngày>)
  V->>I: Iris.exe lname=GM_<ngày> year=2021 (batch) – ghi mã thoát
  I-->>V: Certificates.mdb cập nhật + IrisBatch.log
  V->>H: chép Certificates.mdb + log ra (chỉ-ghi)
  H->>H: mdb-export Certificates.mdb GM_<ngày>Ident > ident.csv
  H->>H: gm.py normalize ident.csv -> iris.jsonl (golden master, gắn phiên bản)
  H->>H: gm.py compare iris.jsonl candidate.jsonl --cases cases.json
```

Chi tiết vận hành:
1. **Sandbox**: VM Windows 10 (ví dụ Parallels Desktop trên máy Mac ARM của người dùng – cần Windows 11 ARM
   chạy được ứng dụng x86 .NET 4.5.2; hoặc máy x86 riêng). Tắt mạng, chụp snapshot sạch trước cài.
2. Cài MSI vào thư mục ghi được (ví dụ `C:\Iris581`), **không** sửa tệp chương trình; ghi lại SHA-256 tệp
   sau cài để chứng minh không thay đổi.
3. Lần chạy đầu: ghi nhận định dạng ngày khi nhập XML, mã số `MannerOfDeath`, tập giá trị `Status/Reject`,
   ánh xạ `LineNb` – cập nhật H-01…H-03 ([05](05-dac-ta-nghiep-vu.md) §9) và tham số `--date-format`,
   `--manner-map` của harness.
4. Bật “Logging MUSE explanation” và trace chuẩn hóa ở một lần chạy riêng để kiểm chứng STD-01, thứ tự
   quy tắc (H-07). Nhật ký là **dữ liệu nội bộ nhóm A**, không chuyển nguyên văn cho nhóm B.
5. Ghi `iris_observed` cho từng ca L0 vào bản sao `cases.json` của nhóm A; chỉ phát hành phần OUT.
6. Mỗi lần chạy lưu: phiên bản Iris/MUSE/bảng, SHA-256 tệp đầu vào và đầu ra, mã thoát, thời gian.

**Giới hạn của đợt này:** chưa chạy bước 1–6 (không có Windows trong môi trường phân tích). Harness đã được
kiểm thử đơn vị (11 ca) và XML sinh ra **hợp lệ theo `IrisExchange.xsd` gốc**; chưa chứng minh Iris nhập được.

## 5. Tiêu chí chấp nhận (đề xuất – Hội đồng chuyên môn quyết định)

| Chỉ số | Ngưỡng L3 | Ngưỡng L5 |
|---|---|---|
| Đồng thuận phân lớp trạng thái (coded/rejected/maybe) | ≥ 98 % | ≥ 97 % |
| UCOD trùng tuyệt đối, khi cả hai đều mã hóa | ≥ 99,5 % (chế độ mã) | ≥ 98 % |
| UCOD trùng 3 ký tự | ≥ 99,8 % | ≥ 99 % |
| Main injury trùng (UC chương XX) | ≥ 99 % | ≥ 97 % |
| Mã nhiều nguyên nhân trùng tập | ≥ 98 % | – |
| Mọi khác biệt được phân loại (§6) | 100 % | 100 % |
| Ca L0/L1 có kỳ vọng chuyên gia độ tin cậy Cao: đạt | 100 % | – |
| Khác biệt phân bố UCOD theo chương ICD (thống kê) | |Δ| < 0,5 điểm % mỗi chương | |Δ| < 1 điểm % |

## 6. Phân loại khác biệt (triage)

| Nhãn | Ý nghĩa | Xử lý |
|---|---|---|
| D1 – Lỗi hệ thống mới | S sai, I đúng theo chuyên gia | Sửa, thêm ca hồi quy |
| D2 – Lỗi/giới hạn Iris | I sai theo ICD-10 Tập 2 | Ghi nhận “khác biệt chấp nhận”, báo Iris Institute |
| D3 – Khác bảng tri thức | Do gói tri thức S khác bảng MUSE | Hội đồng quyết định cập nhật gói |
| D4 – Khác mã hóa văn bản | Khác từ điển/chuẩn hóa | Xử lý ở lớp từ điển |
| D5 – Chưa xác định | Cần chuyên gia | Không đóng ca khi chưa phân xử |

Công cụ `gm.py compare` sinh danh mục `UC_MISMATCH`, `UC_MISMATCH_4TH_CHAR`, `STATUS_MISMATCH`,
`MAIN_INJURY_MISMATCH`, `MULTIPLE_CODES_MISMATCH`, `MISSING_*`, và đối chiếu kỳ vọng chuyên gia
(`EXPECTED_*`, `FORBIDDEN_UC`) cho cả Iris và hệ thống mới.

## 7. Quản trị dữ liệu kiểm thử

- Mặc định chỉ dùng dữ liệu **tổng hợp**. Dữ liệu thật phải ẩn danh (bỏ tên, địa chỉ, `CertImage`, khóa
  gốc; làm tròn ngày sinh/tử về tháng nếu không ảnh hưởng quy tắc) và có phê duyệt bằng văn bản.
- Golden master là **quan sát hành vi** (mã + trạng thái); không chứa bảng quyết định hay nhật ký giải thích
  của Iris.
- Lưu trữ golden master theo phiên bản; không ghi đè. Thay đổi kỳ vọng phải có biên bản hội đồng.

## 8. Kiểm thử hồi quy liên tục

- CI chạy L0 + L1 + so sánh với golden master đã lưu (không cần Iris).
- Mỗi gói tri thức mới: chạy L2 + L3, báo cáo khác biệt so với phiên bản gói trước (diff theo quy tắc) và so
  với golden master Iris cùng năm.
- Tiêu chí chặn phát hành: bất kỳ ca Cao nào thất bại, hoặc chỉ số §5 dưới ngưỡng.
