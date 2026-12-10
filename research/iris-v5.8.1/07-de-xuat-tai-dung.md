# 07. Đề xuất phương án tái dựng (clean-room)

## 1. Mục tiêu và nguyên tắc thiết kế

| # | Nguyên tắc | Hệ quả |
|---|---|---|
| P1 | **Tách tri thức khỏi bộ máy**: quy tắc WHO là mã nguồn; bảng quyết định, từ điển, chuẩn hóa là **dữ liệu có phiên bản** | Đổi năm bảng không cần build lại; kiểm toán được |
| P2 | **Độc lập phân loại**: lõi làm việc với “mã” + thuộc tính; ICD-10 trước, ICD-11 là gói dữ liệu khác | Sẵn sàng chuyển ICD-11 như Iris 6 |
| P3 | **Giải thích được**: mọi quyết định sinh *rule trace* (quy tắc, bảng, dòng bảng, phiên bản) | Thay thế “Explain coding” và phục vụ đào tạo |
| P4 | **Tất định**: cùng đầu vào + cùng gói dữ liệu → cùng đầu ra, không phụ thuộc thứ tự băm/luồng | Điều kiện cho golden master |
| P5 | **Không chứa tài sản Iris**: không mã, không bảng, không định dạng mã hóa của Iris; chỉ tương thích **giao diện dữ liệu** (đọc/ghi XML IrisExchange) | Tuân thủ [01](01-pham-vi-phap-ly-va-phuong-phap.md) |
| P6 | **Tiếng Việt là ngôn ngữ chính** của từ điển và chuẩn hóa | Lý do cốt lõi để có hệ thống riêng |

## 2. Kiến trúc đề xuất

```mermaid
flowchart TB
  subgraph Clients
    WEB[Web SPA<br/>nhập liệu, mã hóa, rà soát reject]
    CLI[CLI batch<br/>tương thích lname/-n/-r, mã thoát]
    EXT[HIS / CRVS / DHIS2<br/>FHIR R4, XML IrisExchange, CSV]
  end
  subgraph API["Dịch vụ ứng dụng (REST/OpenAPI)"]
    CERT[Certificate service<br/>lô, giấy, trạng thái, khóa lạc quan]
    CODE[Coding service<br/>điều phối pipeline]
    KB[Knowledge service<br/>quản lý gói bảng, phê duyệt]
    AUD[Audit & thống kê]
  end
  subgraph CORE["Lõi miền (thư viện thuần, không I/O)"]
    TXT[Text coder<br/>chuẩn hóa VN + từ điển]
    VAL[Validation<br/>DE/CON/INT]
    SEL[UCOD selector<br/>GP, R1–R3, A–F]
    MI[Main injury]
    TR[Rule trace]
  end
  PACK[(Gói tri thức có phiên bản<br/>codes, relations, dictionary,<br/>standardisation, ncic, injury_rank)]
  DB[(PostgreSQL<br/>certificates, lots, audit)]
  ICDAPI[WHO ICD-API<br/>triển khai cục bộ]
  WEB & CLI & EXT --> API
  CERT --> DB
  CODE --> CORE
  KB --> PACK
  CORE --> PACK
  CODE -.tra cứu/ICD-11.-> ICDAPI
  AUD --> DB
```

### Lựa chọn công nghệ (khuyến nghị)

| Lớp | Đề xuất | Lý do | Phương án thay thế |
|---|---|---|---|
| Lõi miền | **Python 3.12+**, kiểu tĩnh (mypy strict), dữ liệu bất biến | Chuyên gia mã hóa đọc được quy tắc; hệ sinh thái kiểm thử tốt (pytest, Hypothesis); hiệu năng đủ (đã biên dịch bảng thành chỉ mục băm) | .NET 8 (C#) nếu đội vận hành quen .NET; Kotlin/JVM |
| Dịch vụ | FastAPI + Pydantic v2, OpenAPI 3.1 | Hợp đồng rõ ràng, sinh client | ASP.NET Core |
| CSDL | PostgreSQL 16 (JSONB cho rule trace) | Mã nguồn mở, đã có trong hạ tầng Bộ | SQL Server |
| Giao diện | React + TypeScript, phím tắt tương đương Iris (Ctrl+U, Ctrl+E, Ctrl+M, Ctrl+T) | Chuyển đổi người dùng nhanh | – |
| Gói tri thức | Thư mục CSV/YAML + `manifest.json` (phiên bản, nguồn, giấy phép, SHA-256), ký số | Kiểm toán, khác biệt (diff) giữa năm | SQLite read-only |
| Triển khai | Container (OCI), chạy được offline tại tỉnh | Tương đương Iris desktop | Bản desktop đóng gói (Tauri/Electron) |
| Chuẩn trao đổi | FHIR R4 (tham khảo HL7 VRDR – Vital Records Death Reporting), XML IrisExchange (tương thích ngược), CSV | Liên thông CRVS | – |

## 3. Mô hình miền

```mermaid
classDiagram
  class Certificate {
    +key
    +sex
    +age
    +dateBirth
    +dateDeath
    +mannerOfDeath
    +pregnancy
    +perinatal
    +surgery
    +injury
    +status
  }
  class CauseLine {
    +position
    +text
    +interval
    +codes
  }
  class CodedTerm {
    +code
    +diseaseStatus
    +interval
    +source
    +dictEntryId
  }
  class CodingResult {
    +ucod
    +mainInjury
    +multipleCodes
    +status
    +rejectReasons
    +maybe
    +trace
  }
  class RuleStep {
    +rule
    +input
    +output
    +tableRef
    +packVersion
  }
  class KnowledgePack {
    +id
    +classification
    +validFrom
    +validTo
    +sha256
    +license
  }
  Certificate "1" *-- "1..6" CauseLine
  CauseLine "1" *-- "0..8" CodedTerm
  Certificate "1" --> "0..1" CodingResult
  CodingResult "1" *-- "*" RuleStep
  CodingResult --> KnowledgePack
```

`CauseLine.position` ∈ {1a, 1b, 1c, 1d, 1e, II}; `CodedTerm.diseaseStatus` ∈ {acute, chronic, congenital, sequel}; `RuleStep.rule` ∈ {GP, R1, R2, R3, A–F, CON, INT, MI}.

## 4. Gói tri thức (thay cho CSDL Tables + bảng MUSE)

| Tệp | Cột tối thiểu | Nguồn hợp pháp đề xuất |
|---|---|---|
| `codes.csv` | code, valid, terminal, asterisk, uc_use, ill_defined, trivial, created_from, affected_by_interval, affected_by_status, valid_from, valid_to | ICD-10 bản tiếng Việt của Bộ Y tế (cần thỏa thuận WHO) + danh sách ill-defined/trivial từ ICD-10 Tập 2 |
| `relations.csv` | anchor, subcode, type (DUE, DS, DSC, ID*, TRIV, LDC, LDP, LMC, LMP, SDC, SMC, SMP), position_constraint, result_code, maybe_reason_id, valid_from, valid_to, source_ref | (1) Xin Iris Institute cấp/cho phép dùng bảng; (2) bản PDF “multicausal rules” BfArM phát hành – kiểm tra điều khoản; (3) tự xây từ ICD-10 Tập 2 và NCHS Manual 2a (tài liệu công khai của chính phủ Mỹ) |
| `maybe_reasons.csv` | id, condition_vi, condition_en | Tự soạn |
| `dictionary.csv` | text_normalized_vi, code1, code2, code3, connected_code, flags, valid_from, valid_to, author, approved_by | Xây mới bằng tiếng Việt từ dữ liệu giấy chứng tử thực tế (ẩn danh) |
| `standardisation.yaml` | stage, key, rank, pattern, replacement, action | Xây mới cho tiếng Việt (bỏ dấu tùy chọn, viết tắt lâm sàng VN, “do”, “sau”, “biến chứng của”…) |
| `ncic.csv` | code, sex, age_min_days, age_max_days, rare, uc_use, prompt | Từ ICD-10 Tập 1 (ghi chú giới/tuổi) |
| `injury_rank.csv` | code, rank | ICD-10 Tập 2 (danh sách ưu tiên tổn thương) |

**Không** chuyển đổi tự động các bảng Iris sang định dạng này (điều khoản “derived from the format”).
Tuổi lưu bằng **ngày** (không dùng mã 3 chữ số như NCIC) để tránh lỗi diễn giải.

## 5. Yêu cầu phi chức năng

| Nhóm | Yêu cầu | Đo |
|---|---|---|
| Hiệu năng | Batch ≥ 200 giấy/giây/nhân CPU; tương tác < 300 ms/giấy (p95) | Benchmark với 100 000 giấy tổng hợp |
| Tính đúng | Xem [08](08-kiem-thu-tuong-duong.md) §5 | Golden master |
| Bảo mật | RBAC (EntryOnly, Coder, Supervisor, KnowledgeAdmin, Admin), SSO, mã hóa khi lưu và truyền, nhật ký kiểm toán bất biến; mật khẩu băm (Argon2id) – **không** lưu mật khẩu khả nghịch như config Iris | Đánh giá ATTT cấp độ theo quy định |
| Dữ liệu cá nhân | Tách định danh (tên, địa chỉ) khỏi dữ liệu y khoa; xuất mặc định ẩn danh | Kiểm tra tuân thủ |
| Khả dụng | Chạy offline tại cơ sở; đồng bộ khi có mạng | – |
| Bảo trì | Bao phủ kiểm thử lõi ≥ 90 % nhánh; mỗi quy tắc có ca kiểm thử; gói tri thức có quy trình đề xuất → duyệt → phát hành | CI |
| Mở rộng | Plug-in phân loại (ICD-11), plug-in ngôn ngữ (chuẩn hóa) | – |

## 6. Rủi ro chính

| Rủi ro | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Không có bảng quyết định hợp pháp tương đương MUSE | Không đạt tương đương UCOD | Ưu tiên M0: liên hệ Iris Institute; song song tự xây bảng cho 50 nhóm nguyên nhân tử vong hàng đầu VN |
| Bản quyền ICD-10 | Pháp lý | Xác nhận phạm vi thỏa thuận WHO của Bộ Y tế |
| Khác biệt diễn giải quy tắc | Sai lệch thống kê | Hội đồng chuyên gia mã hóa phân xử mọi khác biệt differential |
| Iris 5.8.1 đã cũ (hiện 5.8.4 và 6.x) | Mục tiêu “tương đương” lạc hậu | Thiết kế golden master theo phiên bản, mở rộng sang 5.8.4/6.2 |
