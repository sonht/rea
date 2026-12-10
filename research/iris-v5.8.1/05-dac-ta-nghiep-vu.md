# 05. Đặc tả nghiệp vụ và quy tắc đã khôi phục

**Cách đọc:** mỗi quy tắc có `Mã`, mô tả, điều kiện kích hoạt → hành động, **bằng chứng** (E-xxx ở
[10](10-so-dang-ky-bang-chung.md)), **trạng thái** [KC]/[SL]/[CXĐ], **mức tin cậy**, và **ca kiểm chứng**
(GM-xxx trong [golden-master/cases.json](golden-master/cases.json) hoặc kế hoạch ở [08](08-kiem-thu-tuong-duong.md)).
Mã ICD viết **không dấu chấm** (I21.9 → `I219`). Thuật ngữ: *nguyên nhân tử vong nền* (UCOD),
*nguyên nhân chọn tạm* (TUC), *hậu quả trực tiếp* (DS), *liên kết* (linkage), *đặc hiệu* (specificity).

> Quy tắc [SL]/[CXĐ] **không được cài như sự thật** cho đến khi ca kiểm chứng tương ứng đạt trên Iris thật.

## 1. Nhập liệu và kiểm tra hợp lệ (DE)

| Mã | Quy tắc | BC | TT/Mức | Kiểm chứng |
|---|---|---|---|---|
| DE-01 | `CertificateKey` bắt buộc trước khi lưu; trùng khóa trong lô → từ chối (“This certificate key already exists”) | E-040 | KC/Cao | GM-DE-01 |
| DE-02 | `DateDeath` > `DateBirth`; nếu có `DateOfSurgery`, `DateOfInjury` thì `DateDeath` ≥ các ngày này | E-040 | KC/Cao | GM-DE-02 |
| DE-03 | Nếu không nhập tuổi tay: phải có `DateBirth` và `DateDeath`; tuổi phải dương, đúng biểu thức tuổi | E-040 | KC/Cao | GM-DE-03 |
| DE-04 | `Sex` bắt buộc; miền 1, 2, 3–8, 9. `AutosetUnknown=True` → tự điền 9 khi thiếu [SL] | E-040, E-020 | KC/Cao (miền), SL/TB (tự điền) | GM-DE-04 |
| DE-05 | Văn bản dòng ≤ `MaxNumOfChar` (500); ghi chú ≤ 2000; chuỗi “Entity-axis codes” ≤ 120 ký tự | E-040, E-031 | KC/Cao | GM-DE-05 |
| DE-06 | Phần I có 5 dòng a–e khi `FithLine=True`, Phần II một dòng; mỗi dòng tối đa **8 mã** (“More than 8 ICD codes found”) | E-040, E-020 | KC/Cao | GM-DE-06 |
| DE-07 | Không có nguyên nhân nào → không chọn được UC; hướng dẫn nhập “unknown cause (R99)” | E-040 | KC/Cao | GM-REJ-01 |
| DE-08 | Thai sản chỉ cho nữ; `Pregnancy` ∈ {0,1,2,3,9}; `PregnancyContributeDeath` ∈ {0,1,9}; `PlaceOfOccurrence` 0–9; `ActivityCode` 0–4,8,9 | E-040, E-020 | KC/Cao | GM-DE-08 |
| DE-09 | Mã hóa chỉ khi `Status` ∈ {Initial, Rejected, Final} | E-040 | KC/Cao | GM-ST-01 |
| DE-10 | Nhập XML: tên lô phải bắt đầu bằng tiền tố an ninh cấu hình (MImport030); lô phải đóng trước khi nhập/batch | E-040 | KC/Cao | GM-IMP-01 |

## 2. Chuẩn hóa văn bản (STD) – chỉ áp dụng ở chế độ nhập văn bản

| Mã | Quy tắc | BC | TT/Mức | Kiểm chứng |
|---|---|---|---|---|
| STD-01 | Thứ tự: Standardisation0 (tùy chọn, có thể vắng) → Separators → TimeIntervals → Standardisation1 → Standardisation2 → tra Dictionary | E-041, E-020 | SL/TB | GM-STD-01 (bật trace) |
| STD-02 | Trong mỗi bảng, luật được áp theo `MainKey` rồi `Rank` tăng dần (sắp xếp **chuỗi**, ví dụ “0010” < “0020”); mỗi luật là regex .NET `FilterIn` thay bằng `FilterOut` (hỗ trợ `$n`) | E-033, E-041 | SL/Cao | GM-STD-02 |
| STD-03 | Separators: liên từ “and”, “with”, ngoặc, “;”, “ - ”, “ + ” → `,` (tách thành nhiều nguyên nhân cùng dòng); “due to” → `\|` (quan hệ nhân quả **trong** dòng) | E-033 | KC/Cao | GM-STD-03 |
| STD-04 | Std1 chuẩn hóa **trạng thái** (acute/chronic/congenital/sequel(ae) of → Acute/Chronic/Congenital/Sequel) và **ngày** (`ActionVar=YYYYMMDD`) | E-033 | KC/Cao | GM-STD-04 |
| STD-05 | TimeIntervals đổi biểu thức thời lượng thành token `NYears/NMonths/NWeeks/NDays/NHours/NMinutes` (bọc `§…§` khi `UserFlag1`) | E-033, E-020 | KC/Cao | GM-INT-01 |
| STD-06 | Dòng luật chỉ có hiệu lực khi `YearStart ≤ CodingYear ≤ YearEnd` và `DateOut` rỗng | E-033, E-020 | SL/Cao | GM-STD-05 |
| STD-07 | `ApplyStd1InDic=True`: tra từ điển cũng chuẩn hóa Std1 phía khóa từ điển | E-020 | SL/TB | GM-STD-06 |
| STD-08 | Mỗi bước ghi nhật ký `Main key / Rank / Input text / Output text / FilterIn / FilterOut / Action Var` khi bật trace | E-041 | KC/Cao | – |

## 3. Mã hóa từ điển (DIC)

| Mã | Quy tắc | BC | TT/Mức | Kiểm chứng |
|---|---|---|---|---|
| DIC-01 | Khớp **toàn chuỗi** cụm đã chuẩn hóa với `DiagnosisText` (không phân biệt hoa thường [SL]) trong dòng hiệu lực theo năm | E-033, E-020 | SL/TB | GM-DIC-01 |
| DIC-02 | Kết quả: `Icd1` (chính) + `Icd2`, `Icd3` (thêm) + `IcdC` (mã kết nối – cặp “connected codes”, Manual phụ lục) | E-033, E-020 | KC/Cao | GM-DIC-02 |
| DIC-03 | Nhiều dòng cùng `DiagnosisText` = mã thay thế; cách chọn (theo `Likelihood`/`Prompt`/hỏi người dùng) | E-033 | CXĐ | GM-DIC-03 |
| DIC-04 | Cụm không khớp → “Cause of death '…' not coded”; nếu còn cụm chưa mã hóa → To-do + Reject | E-041 | KC/Cao | GM-REJ-02 |
| DIC-05 | `MuseFlags` của mục từ điển được chuyển cho MUSE như thông tin bổ trợ (ví dụ chấn thương “TR”, phủ định `n…`) | E-033 | SL/Thấp | GM-DIC-04 |
| DIC-06 | Chế độ Code: đọc mã trên `CodeLine`, kiểm tra cú pháp (“syntax error”) và mã có trong `ValidIcdCodes` (“invalid ICD code”) | E-041 | KC/Cao | GM-DIC-05 |

## 4. Khoảng thời gian và trạng thái bệnh (INT)

| Mã | Quy tắc | BC | TT/Mức | Kiểm chứng |
|---|---|---|---|---|
| INT-01 | Khoảng thời gian chỉ áp cho mã có `AffectedByInterval=1`; trạng thái chỉ áp cho mã `AffectedByStatus=1`; ngược lại khoảng/trạng thái bị xóa và ghi nhật ký | E-034, E-041 | KC/Cao | GM-INT-02 |
| INT-02 | Nhiều hơn một nguyên nhân trên dòng bị ảnh hưởng bởi khoảng → khoảng không được xử lý | E-041 | KC/Cao | GM-INT-03 |
| INT-03 | Ngày khởi phát không hợp lệ hoặc sau ngày tử vong → lỗi; với `IntervalReject=True` bản ghi **bị reject** | E-041, E-020 | KC/Cao | GM-INT-04 |
| INT-04 | Khoảng thời gian dùng để đổi mã (cấp ↔ mạn, ví dụ ngưỡng 4 tuần cho bệnh tim thiếu máu cục bộ theo ICD-10) | E-050 | SL/TB | GM-INT-05 |
| INT-05 | `IntervalII=False`: không xử lý khoảng thời gian ở Phần II | E-020 | SL/TB | GM-INT-06 |

## 5. Thay thế mã và kiểm tra nhất quán (SUB, CON)

| Mã | Quy tắc | BC | TT/Mức | Kiểm chứng |
|---|---|---|---|---|
| SUB-01 | `IcdSubstitution.Type=Before`: thay `IcdIn` (+`IcdCIn`) bằng `IcdOut1..3` **trước** khi gọi MUSE; ghi `SubstitutedCodes` | E-035, E-041 | KC/Cao | GM-SUB-01 |
| SUB-02 | Mã tạo thêm kiểu NCHS (5 ký tự, `usCreated=1`) chỉ dùng ở lớp xử lý; khi xuất UCOD quy về `nonCreatedCode` | E-036, E-035 | SL/Cao | GM-SUB-02 |
| SUB-03 | Xóa ký tự thứ 5 / mã lặp (“5thChar … deleted”, “Double code”) | E-041 | KC tồn tại / CXĐ điều kiện | GM-SUB-03 |
| CON-01 | Giới: mã chỉ dành cho một giới (`Sex` F/M) mà bản ghi khác giới → cảnh báo/hỏi “May be inconsistent…”; batch → reject [SL] | E-034, E-040 | KC thông báo / SL hành động | GM-CON-01 |
| CON-02 | Tuổi ngoài `[LowerAgeLimit, UpperAgeLimit]` → cảnh báo/reject (mã hóa tuổi xem [04](04-mo-hinh-du-lieu.md) §2) | E-034 | SL/TB | GM-NCIC-AGE-01..04 |
| CON-03 | `RareDisease=Y` → hỏi giữ mã; không giữ → reject | E-034, E-040 | KC/Cao | GM-CON-03 |
| CON-04 | `UnderlyingCauseUse=N` (2 451 mã) hoặc `underlyingCauseUse=0` trong Codes.csv: “invalid as underlying cause. The record will be rejected” | E-034, E-036, E-040 | KC/Cao | GM-CON-04 |
| CON-05 | `StrictMoDCheck`/`StrictMoDUCCheck`: hoàn cảnh tử vong (MoD) không khớp UCOD → cảnh báo/sửa | E-020, E-040 | KC tồn tại / CXĐ bảng khớp | GM-CON-05 |
| CON-06 | `InconsistentFor` (ví dụ `U`) buộc xem lại thủ công cho tổ hợp mã | E-020 | SL/TB | GM-CON-06 |
| CON-07 | Kiểm tra nhất quán cuối trên mã nhiều nguyên nhân chỉ khi đặt “Compulsory” | E-041 | KC/TB | – |

## 6. Chọn nguyên nhân tử vong nền – MUSE (UC)

### 6.1 Nguồn tri thức

MUSE cài đặt **quy tắc WHO ICD-10 Tập 2 (mục 4.1–4.2)** dựa trên **bảng quyết định** kiểu ACME/NCHS do
Iris Institute duy trì (E-050, E-051). Bảng phân loại theo ISTAT (E-051): bảng mã hợp lệ (NCHS A,B,C,G,H:
hợp lệ, ill-defined, trivial, created codes), **bảng nhân quả** (NCHS D – quan hệ DUE, cho GP/Rule 1/2),
**bảng sửa đổi** (NCHS E – Rule 3, A, C, D), **bảng Maybe** (NCHS F – nhân quả có điều kiện, lý do ở
`Reasonid.csv`).

### 6.2 Kiểu quan hệ trong bảng quyết định [KC] (định nghĩa nguyên văn từ tệp giao diện, E-042)

| Kiểu | Định nghĩa trong Iris | Quy tắc WHO |
|---|---|---|
| DueTo | Anchor is due to subcode | GP / Rule 1 (chuỗi nhân quả hợp lệ) |
| DS | Anchor obviously caused by subcode | Rule 3 |
| DSC | Anchor obviously caused by, they combine to recode | Rule 3 + kết hợp |
| IDDC | Subcode due to ill-defined anchor, they combine to recode | Rule A |
| IDMC | Ill-defined anchor code combine to subcode to recode | Rule A |
| ID | Ill-defined condition | Rule A |
| SENDC / SENMC | Subcode due to / always combines with R54, recode | Rule A (đã bỏ từ bản 2016 theo ISTAT) |
| TRIV | Trivial condition | Rule B |
| LDC | Subcode due to anchor, they link to recode | Rule C (vị trí “due to”) |
| LDP | Subcode due to anchor, subcode is preferred | Rule C |
| LMC | Subcode always links with anchor to recode | Rule C (bất kể vị trí) |
| LMP | Subcode always preferred over anchor | Rule C |
| SDC | Subcode due to anchor, they combine to more specific recode | Rule D |
| SMC | Subcode always combines with anchor to more specific recode | Rule D |
| SMP | More specific subcode preferred over anchor code | Rule D |

Quy ước hậu tố [SL] Cao: `D…` = chỉ khi subcode được ghi “do” anchor (vị trí), `M…` = khi có mặt bất
kỳ đâu (mention); `…P` = chọn subcode (preferred), `…C` = kết hợp thành mã mới (combine).

### 6.3 Thuật toán (đặc tả độc lập theo WHO) – [SL] Cao cho cấu trúc, [CXĐ] cho chi tiết bảng

```text
INPUT : các dòng 1a..1e, II; mỗi dòng là danh sách mã (theo thứ tự ghi), quan hệ '|' trong dòng
OUTPUT: UCOD, vết quy tắc (rule trace), cờ Maybe/Reject

1. Chuẩn bị: bỏ mã dấu sao khỏi lựa chọn; đánh dấu ill-defined, trivial; created codes giữ nguyên.
2. BƯỚC CHỌN (Step 1)
   2.1 General Principle: nếu nhiều hơn một tình trạng và tình trạng DUY NHẤT trên dòng thấp nhất
       được dùng của Phần I có thể gây ra MỌI tình trạng ở trên (theo bảng nhân quả) → TUC = nó.
   2.2 Rule 1: nếu GP không áp dụng và có chuỗi nhân quả kết thúc ở tình trạng ghi ĐẦU TIÊN trên
       giấy → TUC = nguyên nhân khởi phát của chuỗi; nhiều chuỗi → chuỗi được ghi trước.
   2.3 Rule 2: không có chuỗi như vậy → TUC = tình trạng ghi đầu tiên.
   2.4 Rule 3: nếu TUC hiển nhiên là hậu quả trực tiếp (DS/DSC) của tình trạng khác ở Phần I
       hoặc II → chọn tình trạng gốc đó (lặp lại đến khi ổn định).
3. BƯỚC SỬA ĐỔI (Step 2) – áp lần lượt, sau mỗi thay đổi áp lại Rule 3 khi WHO yêu cầu
   A  Lão suy & ill-defined: TUC ill-defined/R54 và có tình trạng khác xác định → chọn lại như
      thể không có tình trạng ill-defined (trừ R95 – không coi là ill-defined).
   B  Trivial: TUC là tình trạng nhẹ không gây tử vong (không có biến chứng/không phải nguyên nhân)
      → bỏ qua và chọn lại.
   C  Linkage: TUC liên kết với tình trạng khác theo LDC/LDP/LMC/LMP → mã kết hợp/ưu tiên.
   D  Specificity: TUC mô tả chung, có tình trạng đặc hiệu hơn cùng bản chất (SDC/SMC/SMP).
   E  Giai đoạn sớm/muộn: chọn giai đoạn tiến triển hơn khi cùng bệnh.
   F  Di chứng: TUC là dạng cấp nhưng có bằng chứng tình trạng đã kết thúc → mã di chứng
      (B90–B94, E64, E68, G09, I69, O97, Y85–Y89) theo từng nhóm.
4. Kiểm tra cuối: UCOD có underlyingCauseUse=1? không → thay thế theo bảng hoặc Reject.
   UCOD chương XIX (S00–T98) không hợp lệ làm UC → dùng mã nguyên nhân ngoại sinh (chương XX).
5. Nếu quan hệ quyết định là Maybe (bảng F) → kết quả có cờ AcmeMayBe + lý do Reasonid → To-do.
6. Không xác định được → Status=Rejected, UCCode rỗng ("Record rejected! Underlying cause cannot
   be selected").
```

### 6.4 Quy tắc cụ thể có bằng chứng từ release notes Y2021S2 [KC] (E-006)

| Mã | Quy tắc | Kiểm chứng |
|---|---|---|
| UC-RN-01 | `U129` (vắc-xin COVID-19 gây tác dụng phụ khi dùng điều trị) được nhận là **mã nguyên nhân ngoại sinh**; có thể chọn main injury chương XIX cho UCOD này | GM-RN-01 |
| UC-RN-02 | DS mới: `T880`, `T881`, `T886`, `T887` (biến chứng sau tiêm chủng) là hậu quả hiển nhiên của `Y580–Y599`, `U129` → UCOD là mã ngoại sinh, T88x là main injury [SL cho đầu ra] | GM-RN-02 |
| UC-RN-03 | SMP mới: TUC = `P359` và có nhắc `U109` (MIS liên quan COVID-19) → UCOD = `U109` | GM-RN-03 |
| UC-RN-04 | Linkage mới: COVID-19 (`U071`/`U072`) hoặc hậu COVID-19 (`U099`) được ghi là nguyên nhân của hội chứng viêm → mã `U109` | GM-RN-04 |
| UC-RN-05 | Linkage mới: COVID-19/hậu COVID-19 là nguyên nhân của hội chứng Kawasaki (`M303`) → `U109` | GM-RN-05 |
| UC-RN-06 | Nguyên tắc chung trong bảng: **mọi tổn thương là DS của mọi nguyên nhân ngoại sinh**; đã **xóa** “`S729` DS `Y839`”. Ca: 1a gãy cổ xương đùi `S729`; II phẫu thuật bắc cầu động mạch vành `Y832` vì `I251` → trước đây chọn `I25x` (sai), nay không còn | GM-RN-06 |
| UC-RN-07 | Bảng nhiều nguyên nhân: **reject để mã hóa thủ công** khi có `U129` | GM-RN-07 |
| UC-RN-08 | Iris/MUSE **không** xử lý tự động hoàn toàn; phải xem lại thủ công sau batch: rối loạn sau thủ thuật (`E89`, `G97`, `H59`, `H95`, `I97`, `K91`, `M96`, `N99`), `O00–O99`, `Y40–Y84`, `Y880–Y883`, `U129` | GM-RN-08 |

### 6.5 Main injury (MI) [KC] (E-040, E-020)

| Mã | Quy tắc |
|---|---|
| MI-01 | Chỉ áp khi UCOD ∈ chương XX (`V01–Y98`); main injury phải ∈ chương XIX (`S00–T98`) |
| MI-02 | Tự động chọn theo danh sách ưu tiên ICD-10 Tập 2 (`injury_rank.csv`): hạng nhỏ hơn ưu tiên hơn; mã không có hạng → “Rank not found”; thiếu tệp → “No main injury rank file is available” |
| MI-03 | Mã chương XIX không phù hợp với UCOD chương XX → bị từ chối (MCodingManager017/019) |
| MI-04 | `Main injury required` bật: UCOD chương XX thiếu main injury → reject khi rời bản ghi |
| MI-05 | Bản ghi chương XX có **cả tổn thương và ngộ độc** → reject để xem lại |
| MI-06 | Quy tắc chọn khi đồng hạng **[CXĐ]** (giả thuyết: theo thứ tự ghi) – GM-MI-03 |

## 7. Reject và To-do (REJ)

| Mã | Điều kiện reject | Nguồn | Mức |
|---|---|---|---|
| REJ-01 | Không chọn được UCOD | MCodingManager003a | KC/Cao |
| REJ-02 | Còn cụm văn bản chưa mã hóa | MLog021 | KC/Cao |
| REJ-03 | Lỗi khoảng thời gian (`IntervalReject`) | MLog024/050 | KC/Cao |
| REJ-04 | Không nhất quán (giới/tuổi/hiếm/UC-use) | MLog053, MNonConsistentIcdCodes004 | KC/Cao |
| REJ-05 | Cờ `RejectB*` (batch) / `RejectI*` (tương tác): có văn bản ở Comments (1), FreeText (2), ReasonSurgery (3), ExternalFreeText (4); phẫu thuật gần (5,6); tổn thương gần (7); trường ACME rỗng (I8); mang thai (I9); chu sinh (I10) | MRejectB*/I* | KC/Cao |
| REJ-06 | Coder reject (thủ công) – có thể đánh dấu “Do not recode in batch processing” | UI | KC/Cao |
| REJ-07 | Maybe (`AcmeMayBe`) – thống kê riêng trong lô | frmBatchStatistics | KC tồn tại / SL hành vi |
| REJ-08 | Danh sách xem lại thủ công theo UC-RN-07/08 | RN | KC/Cao |

## 8. Xử lý lô (BAT) [KC]

- BAT-01: Chọn phạm vi theo số bản ghi hoặc `CertificateKey`, hoặc dải lô; tùy chọn bỏ qua bản ghi
  `Coding=Manual` và bản ghi `CoderReject`. Lỗi phạm vi: From/To không hợp lệ, To < From, khóa không tồn tại.
- BAT-02: Nhật ký `NameOfDatabaseyyyymmddIrisBatch.log`; tùy chọn trace chuẩn hóa (định dạng dòng:
  `CertificateKey; LineNb; Table; MainKey; Rank; FilterIn; Text in; FilterOut or Action Var; Text out`) và
  giải thích MUSE.
- BAT-03: Thống kê lô: tổng, Rejected, AcmeMayBe… (frmBatchStatistics/frmLotStatistics).
- BAT-04: Dòng lệnh và mã thoát – [04](04-mo-hinh-du-lieu.md) §6.

## 9. Danh sách giả thuyết mở (ưu tiên kiểm chứng)

| # | Giả thuyết | Vì sao quan trọng | Ca |
|---|---|---|---|
| H-01 | Ánh xạ `LineNb` ↔ dòng | Vị trí quyết định GP/Rule 1 | GM-ST-02 |
| H-02 | Định dạng chuỗi `AcmeCodes`, `MultipleCodes`, `SelectedCodes` | Là đầu ra so sánh chính | GM-OUT-01 |
| H-03 | Tập giá trị `Status`/`Reject` | So sánh trạng thái | GM-ST-03 |
| H-04 | Mã hóa tuổi NCIC | Kiểm tra nhất quán | GM-NCIC-AGE-* |
| H-05 | Ý nghĩa `MuseFlags` | Ảnh hưởng chọn UC | GM-DIC-04 |
| H-06 | Cách chọn mục từ điển trùng văn bản | Mã hóa văn bản | GM-DIC-03 |
| H-07 | Thứ tự áp A–F và lặp Rule 3 trong MUSE 2.9.1 | Lõi tương đương | Bộ GM-UC-* |
