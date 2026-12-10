# 04. Mô hình dữ liệu, định dạng trao đổi và tham số cấu hình

Lược đồ đọc bằng `mdb-schema` trên bản sao (chỉ đọc). Chỉ ghi **cấu trúc và thống kê**; nội dung bảng
không được sao chép vào repo (xem [01](01-pham-vi-phap-ly-va-phuong-phap.md) §1). Bằng chứng E-030…E-036.

## 1. CSDL Certificates (dữ liệu nghiệp vụ)

### 1.1 Bảng `<Lot>Ident` – một dòng/giấy chứng tử [KC]

| Nhóm | Cột (kiểu) | Ý nghĩa / miền giá trị | Mức |
|---|---|---|---|
| Khóa | `CertificateKey` (text ≤30) | Khóa chính, duy nhất trong lô (MDataEntry003) | [KC] |
| Kiểm soát | `LastChange` (datetime) | Dấu thời gian sửa – dùng phát hiện xung đột đa người dùng (MCertificate017a) | [SL] Cao |
| Nhân khẩu | `DateBirth`, `DateDeath` (datetime), `Age` (text), `Sex` (text) | Sex: 1 nam, 2 nữ, 3–8 không rõ, 9 thiếu. Age tính từ ngày hoặc nhập tay | [KC] Manual |
| Hoàn cảnh | `MannerOfDeath` (int) | 0 = khởi tạo; các giá trị khác theo mẫu WHO (bệnh, tai nạn, tự tử, bị giết, chờ điều tra, không rõ, không điền). Mã số cụ thể **[CXĐ]** | |
| Kết quả | `UCCode`, `MainInjury` | UCOD (không dấu chấm), tổn thương chính (chương XIX) | [KC] |
| Trạng thái | `Status`, `Reject`, `Coding`, `CoderReject`, `CodingVersion`, `CodingFlags` | Status khởi tạo “Initial”, Reject “No”, Coding “Automatic”/“Manual” | [KC] |
| Vết xử lý | `SelectedCodes`, `SubstitutedCodes`, `ErnCodes`, `AcmeCodes`, `MultipleCodes`, `ToDoList`, `DiagnosisModified` | Mã đã chọn từ từ điển/nhập trực tiếp; mã sau thay thế; ERN (entity reference number – di sản MMDS); chuỗi đầu vào MUSE (“Acme1Input”); mã nhiều nguyên nhân cho thống kê; danh sách việc cần làm | [KC] tên; định dạng chuỗi **[CXĐ]** |
| Ghi chú | `Comments`, `FreeText` (memo) | Văn bản tự do; có thể kích hoạt reject (RejectB1/B2, I1/I2) | [KC] |
| Phẫu thuật | `RecentSurgery`, `DateOfSurgery`, `ReasonSurgery` | Phẫu thuật trong 4 tuần | [KC] |
| Ngoại sinh | `DateOfInjury`, `PlaceOfOccurrence` (0–9), `ActivityCode` (0–4, 8, 9), `ExternalFreeText` | Mã nơi xảy ra và hoạt động theo ICD-10 chương XX | [KC] |
| Mẹ/chu sinh | `Pregnancy` (0,1,2,3,9), `PregnancyContributeDeath` (0,1,9), `Stillbirth`, `MultiplePregnancy`, `CompletedWeeks`, `BirthWeight`, `AgeOfMother`, `ConditionsMother` | Pregnancy: 0 lúc tử vong, 1 trong 42 ngày, 2 từ 43 ngày–1 năm, 3 không mang thai, 9 không rõ | [KC] |
| Khám nghiệm | `AutopsyRequested`, `AutopsyUsed` | | [KC] |
| Định danh cá nhân | `Name`, `Address`, `Residence` | **Dữ liệu cá nhân** – phải ẩn khi xuất (Manual khuyến cáo) | [KC] |
| Ảnh | `CertImage` | Đường dẫn ảnh giấy chứng tử (BMP/JPG/GIF/TIF/PDF) | [KC] |

Bảng `tmpIrisIdent` thiếu cột `CodingFlags` so với mẫu → bảng tạm cho nhập XML từ phiên bản cũ [SL] Trung bình.

### 1.2 Bảng `<Lot>MedCod` – một dòng/dòng chẩn đoán [KC]

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `CertificateKey` | text | Khóa ngoại → Ident |
| `LineNb` | int | Số dòng: 1a…1e (Phần I), Phần II. Ánh xạ số ↔ dòng **[CXĐ]** (giả thuyết 1–5 = a–e, 6 = II theo `MLinename001…006`) |
| `TextLine` | memo | Văn bản chẩn đoán nguyên gốc |
| `CodeLine` | text | Mã ICD của dòng (phân tách bằng `CauseSeparator` “,” ; nhân quả `CausalSeparator` “\|”) |
| `IntervalLine` | text | Khoảng thời gian (dạng `xYears`, `xMonths`… sau chuẩn hóa) |
| `CodeOnly` | text | Dòng chỉ nhận mã, bỏ mã hóa văn bản |
| `LineCoded` | text | Cờ dòng đã mã hóa |

## 2. CSDL Tables (tri thức phụ thuộc ngôn ngữ)

Mọi bảng có **cột lịch sử chung**: `YearStart`, `YearEnd` (hiệu lực theo năm mã hóa, `9999` = mở),
`DateIn/UserIn` (bắt buộc, thiếu thì dòng bị bỏ qua – Manual), `DateOut/UserOut` (xóa mềm), `Comments`.
Đây là mô hình **lịch sử hóa (temporal)** cần giữ nguyên trong hệ thống mới.

| Bảng | Cột chính | Ngữ nghĩa | Mức |
|---|---|---|---|
| `Dictionary` / `DictionaryDT` | `DiagnosisText`, `Icd1` (mã chính), `IcdC` (mã kết nối), `Icd2`, `Icd3`, `MuseFlags`, `CodingFlag`, `Likelihood`, `Prompt`, `OKForMultipleCodes`, `FixForDT`, `DesignedByDT`, `NoStand1ByDT`, `NoStand2ByDT` | Tra cứu văn bản đã chuẩn hóa → 1–3 mã + mã kết nối. Nhiều dòng cùng `DiagnosisText` = mã thay thế. `MuseFlags` truyền gợi ý cho MUSE (ví dụ TR, RH, P, EM, TH, MET, A; tiền tố `n` = phủ định) | [KC] cột; ý nghĩa cờ **[CXĐ]** |
| `Separators` | `MainKey`, `Rank`, `FilterIn` (regex), `FilterOut` | Tách một dòng thành các cụm: liên từ “and/with”, dấu ngoặc, “;”, “+” → `,` (nhiều nguyên nhân trên dòng); “due to” → `\|` (quan hệ nhân quả trong dòng) | [KC] |
| `Standardisation0/1/2` | `MainKey`, `Rank`, `FilterIn`, `FilterOut`, `ActionVar`, `NoApplyForDT`, `AddResultInDT` | Viết lại chuỗi bằng regex (.NET, hỗ trợ nhóm `$1`). Std1: trạng thái bệnh (Acute/Chronic/Congenital/Sequel), ngày tháng (`ActionVar=YYYYMMDD`), tách liệt kê; Std2: chuẩn hóa từ vựng (từ đồng nghĩa, viết tắt, chính tả) | [KC] |
| `TimeIntervals`, `TimeIntervals_Ref` | như trên | Nhận dạng khoảng thời gian trong văn bản → mã chuẩn `§NYears§`, `§NMonths§`, `§NWeeks§`, `§NDays§`, `§NHours§`, `§NMinutes§` (dấu `§` khi bật `UserFlag1`) | [KC] |
| `ValidIcdCodes` | `Icd`, `Label`, `Asterisk`, `AffectedByInterval`, `AffectedByStatus`, `NationalExtension`, `ActionVar` | Danh mục mã hợp lệ; cờ mã dấu sao; mã bị ảnh hưởng bởi khoảng thời gian/trạng thái (đổi mã cấp ↔ mạn, di chứng…) | [KC] |
| `NonConsistentIcdCodes` (`_NewFormat`) | `ncicId`, `Icd`, `Icd2`, `InconsistentFor`, `Sex`, `SexConsistency`, `LowerAgeLimit`, `UpperAgeLimit`, `AgeConsistency`, `RareDisease`, `PromptRare`, `UnderlyingCauseUse`, `PromptUc` | Kiểm tra hợp lý: giới (`Sex` F/M/9; `SexConsistency` M = bắt buộc?), tuổi (giới hạn mã hóa 3 chữ số), bệnh hiếm (Y/N/J), không dùng làm UCOD (`UnderlyingCauseUse=N`); `InconsistentFor` (ví dụ `U` = ép xem lại) | [KC] cột; ngữ nghĩa M/C **[CXĐ]** |
| `IcdSubstitution` | `IcdIn`, `IcdCIn`, `IcdOut1..3`, `Type` (`Before`/`USCreated`), `Origin`, `NationalExtension` | Thay mã trước khi chọn (`Before`) và quy đổi mã tạo thêm kiểu NCHS (`USCreated`) | [KC] |

**Mã hóa tuổi trong NCIC [SL] Trung bình:** số 3 chữ số, chữ số đầu là đơn vị. Quan sát: giới hạn trên
`201`, `255`, `324` và dưới `0`, `202`, `212`. Giả thuyết: `2nn` = nn năm, `3nn` = 100+nn năm, `0`/`1nn`
= dưới 1 năm (ngày/tháng). Kiểm chứng: ca GM-NCIC-AGE-01..04 ([08](08-kiem-thu-tuong-duong.md)).

## 3. Tệp dữ liệu MUSE và phụ trợ

| Tệp | Định dạng | Cột | Ghi chú |
|---|---|---|---|
| `spec<ver>-Codes.csv` | CSV `;`, Latin-1, có tiêu đề | `code;label;terminal;underlyingCauseUse;usCreated;nonCreatedCode` | `terminal`=1: mã lá; `underlyingCauseUse`=1: được phép làm UCOD; `usCreated`=1: mã tạo thêm (5 ký tự, ví dụ dạng `X0000`) → `nonCreatedCode` là mã ICD-10 chính thức tương ứng |
| `spec<ver>-Muse.csv.DES` | Nhị phân mã hóa | – | Không phân tích (cấm). Tên gợi ý: CSV được mã hóa DES [SL] |
| `injury_rank-<ver>.csv` | `mã;hạng`, không tiêu đề | hạng 1–13, 1a–1f | Theo danh sách ưu tiên tổn thương ICD-10 Tập 2; một số mã chuyển hạng 6→7 vì thuộc danh sách trivial (Manual) |
| `Reasonid-<ver>.csv` | `id;câu`, không tiêu đề | 0 = “Without Maybe”, 1 = “Undefined Reason”, ≥2 điều kiện | Ngữ pháp: “Addr …” (anchor/địa chỉ) / “Suba …” (subaddress) – thuật ngữ ACME |

## 4. Định dạng trao đổi XML `IrisExchange` [KC]

Gốc `<Iris>` (namespace `http://tempuri.org/IrisExchange.xsd`) chứa nhiều `<Certificate>` với các phần tử
theo **đúng thứ tự** (xs:sequence), tất cả kiểu `xs:string`:

`CertificateKey`?, `DateBirth`, `DateDeath`, `Sex`?, `MannerOfDeath`, `UCCode`?, `MainInjury`?, `Status`,
`Reject`, `Coding`, `SubstitutedCodes`?, `ErnCodes`?, `AcmeCodes`?, `Comments`?, `FreeText`?,
`CodingVersion`?, `ReasonSurgery`?, `DateOfSurgery`?, rồi với mỗi dòng `X` ∈ {Ia, Ib, Ic, Id, Ie, II}:
`TextLineX`?, `CodeLineX`?, `IntervalLineX`?  (`?` = minOccurs 0, nillable).

Nhận xét: XSD **không** có tuổi, nơi xảy ra, hoạt động, thai sản, chu sinh, `MultipleCodes`,
`SelectedCodes` → XML không mang đủ dữ liệu cho mọi quy tắc. Bộ golden master phải dùng **CSDL
Certificates** làm kênh vào/ra chính, XML là kênh phụ.

## 5. Tham số cấu hình (`Iris.Properties.Settings`) [KC]

| Nhóm | Tham số (mặc định) | Ảnh hưởng hành vi |
|---|---|---|
| Kết nối | `TableConnection/CertificateConnection` (OLEDB), `*Provider` (Microsoft.Jet.OLEDB.4.0), `*Path`, `*Server`, `*Database`, `*UserIdentification`, `*Psw` | Chọn CSDL |
| Năm & từ điển | `CodingYear` (2021), `StartYear` (2015), `EndYear` (2025), `CurrentDictionary` (Dictionary) | Lọc dòng theo `YearStart..YearEnd` |
| Chế độ | `EntryMode` (Text), `NewEntryMode` (Regular), `CodeOnlyAlways` (False), `DataEntryOnly` (False), `EntryLevel` (Admin), `UIRestricted` | Nhập văn bản hay mã |
| Phân tách | `CauseSeparator` (`,`), `CausalSeparator` (`\|`) | Cú pháp `CodeLine` |
| Chuẩn hóa | `ApplyStd1InDic` (True), `TextUpperCase` (False), `MaxNumOfChar` (500), `MaxNumOfCharComment` (2000) | |
| Khoảng thời gian | `IntervalReject` (True), `IntervalII` (False), `IntervalAndMedicalTextConcat` (True), `IntervalStandOnMedicalField` (True), `AutosetUnknown` (True) | Lỗi khoảng thời gian gây reject |
| Kiểm tra | `StrictMoDCheck`, `StrictMoDUCCheck` (False), `MaternalDeath`, `PerinatalDeath` (True), `MainInjuryReject` (False), `RejectMode` (MainInjury) | Kiểm tra hoàn cảnh tử vong ↔ UCOD |
| Cờ reject | `RejectB1..B10`, `RejectI1..I10` (False) | Reject khi có văn bản ở trường comments/free text/surgery/external, phẫu thuật gần, tổn thương gần, mang thai, chu sinh, ACME rỗng (I8). B = chế độ Batch, I = Interactive [SL] Cao |
| Giao diện | `FithLine` (True: dòng 1e), `HideDates`, `DisplayEntireTextLine`, `ShowSingleErrorMessages`, `EnableFixedComments`, `ACMEInBold`, `RecodeAfterNextReject` | |
| Nhật ký | `DisableLog` (False), `LoggingMuseExplanation` (False), `BatchTracePath` (`..\Iris\`) | |
| Tùy biến | `UserFlag1..10` (UserFlag1 = dùng `§` làm dấu khoảng thời gian), `UserString1..5` (UserString1 = tệp ngôn ngữ), `UserPath1` (ảnh giấy chứng tử), `UserOption` (99) | |
| Bảo mật | `PswAdmin`, `PswCoder`, `PswEntryOnly`, `PswHyper`, `MaintenancePwd`, `UserRights` | Giá trị mã hóa – **đã lược bỏ** |

## 6. Dòng lệnh và mã trả về [KC] (Manual 5.8.1)

`Iris.exe lname=<tên lô> [year=<năm>] [-n] [-r]` — `-n`: chỉ mã hóa bản ghi `Initial`; `-r`: mã hóa lại
từng dòng. Mã thoát: `0` thành công · `2` không bản ghi nào được mã hóa · `4` lỗi khởi tạo MUSE · `5` lỗi
CSDL Tables · `6` lỗi mã hóa · `7` lỗi riêng của lô · `8` tham số sai · `9` lỗi kỹ thuật/thiếu `Iris.exe.config`.
Đây là **giao diện chính cho differential testing tự động**.
