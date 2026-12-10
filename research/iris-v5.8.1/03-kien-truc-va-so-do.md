# 03. Kiến trúc và sơ đồ khôi phục

> Các sơ đồ là **mô hình hành vi** dựng từ hiện vật cho phép (cấu hình, chuỗi giao diện/nhật ký, lược đồ,
> Manual công khai). Chúng **không** phải call graph/CFG của mã Iris (không dịch ngược). Mỗi sơ đồ ghi
> mức bằng chứng. Thứ tự bước dựa trên trình tự thông báo nhật ký `MLog001…MLog058` và Manual 5.8.1.

## 1. Sơ đồ thành phần (component) – [KC] thành phần, [SL] quan hệ

```mermaid
flowchart TB
  subgraph Client["Iris.exe (.NET 4.5.2, WinForms)"]
    UI[Giao diện<br/>frmCertificateInternational, frmOptions4,<br/>frmDictionary, frmStandardization, frmNcicBrowser,<br/>frmBatchProgress5, frmImport, frmExplain, frmMainInjury]
    LOT[Quản lý lô<br/>LotManager]
    DE[Nhập liệu & kiểm tra<br/>DataEntry]
    CM[CodingManager<br/>mã hóa dòng, khoảng thời gian, thay thế mã,<br/>kiểm tra nhất quán, main injury]
    STD[Chuẩn hóa văn bản<br/>Std0 → Separators → TimeIntervals → Std1 → Std2]
    DIC[Tra từ điển<br/>Dictionary]
    BAT[Xử lý lô / dòng lệnh<br/>BatchProcess]
    IMP[Nhập/xuất XML<br/>IrisExchange]
    DL[DataLayer<br/>OLEDB / Npgsql / MySql / Oracle]
  end
  MUSE[Muse291.dll<br/>MUSE 2.9.1]
  SPEC[(specV2021SR30<br/>-Muse.csv.DES + -Codes.csv)]
  CFG[(Iris.exe.config / user.config<br/>MuseUserOptions.xml)]
  TDB[(Iris-Tables DB)]
  CDB[(Iris-Certificates DB)]
  RANK[(injury_rank.csv)]
  REASON[(Reasonid.csv)]
  UI --> LOT & DE & CM & BAT & IMP
  CM --> STD --> DIC
  CM --> MUSE
  MUSE --> SPEC
  CM --> RANK
  MUSE -.giải thích Maybe.-> REASON
  LOT & DE & BAT & IMP & DIC & CM --> DL
  DL --> TDB & CDB
  UI --> CFG
  MUSE --> CFG
```

## 2. Sơ đồ triển khai – [KC]

```mermaid
flowchart LR
  subgraph WS["Máy trạm Windows 7–10 (≥1024×768, 100% scaling)"]
    EXE[Iris.exe + DLL] --- UCFG[%LOCALAPPDATA%\Iris_Core_Group\user.config]
    EXE --- MCFG[MuseConfiguration\MuseUserOptions.xml<br/>hoặc %MUSE_CONFIG_PATH%]
  end
  subgraph FS["Thư mục ghi được / máy chủ tệp"]
    MDB1[(Iris-Tables .mdb)]
    MDB2[(Iris-Certificates .mdb)]
    LOG[Nhật ký batch<br/>NameOfDatabaseyyyymmddIrisBatch.log]
  end
  subgraph DBS["Tùy chọn: máy chủ CSDL"]
    SQL[(MSSQL / Oracle / PostgreSQL / MySQL)]
  end
  EXE -- Jet OLEDB 4.0 --> MDB1 & MDB2
  EXE -- ADO.NET --> SQL
  EXE --> LOG
```

## 3. Sơ đồ luồng dữ liệu mức 1 (DFD) – [SL] Cao

```mermaid
flowchart LR
  P((Người nhập liệu /<br/>mã hóa viên))
  X[[Hệ thống khác<br/>XML IrisExchange]]
  P -- giấy chứng tử --> D1[1. Nhập liệu & kiểm tra hợp lệ]
  X -- XML --> D2[2. Nhập lô]
  D1 & D2 --> S1[(Certificates:<br/>xxxIdent, xxxMedCod)]
  S1 --> D3[3. Mã hóa nhiều nguyên nhân<br/>văn bản → mã ICD]
  T1[(Tables: Std*, Separators,<br/>TimeIntervals, Dictionary)] --> D3
  D3 --> D4[4. Thay thế mã & kiểm tra nhất quán]
  T2[(Tables: IcdSubstitution,<br/>ValidIcdCodes, NCIC)] --> D4
  D4 --> D5[5. Chọn UCOD – MUSE]
  T3[(spec*-Muse, spec*-Codes)] --> D5
  D5 --> D6[6. Chọn main injury<br/>nếu UCOD thuộc chương XX]
  T4[(injury_rank)] --> D6
  D6 --> S1
  S1 --> D7[7. Xuất XML / thống kê / To-do]
  D7 --> P
  D7 --> X
```

## 4. Pipeline mã hóa một giấy chứng tử (thay cho CFG) – [SL]

```mermaid
flowchart TD
  start([Recode / Batch]) --> chkStatus{Status ∈<br/>Initial, Rejected, Final?}
  chkStatus -- không --> e1[/Lỗi MCertificate006/]
  chkStatus -- có --> loop[Với mỗi dòng 1a…1e, II]
  loop --> codeOnly{CodeOnly<br/>hoặc chế độ Code?}
  codeOnly -- có --> parseCodes[Đọc mã ICD trên dòng<br/>kiểm tra cú pháp & mã hợp lệ]
  codeOnly -- không --> std0[Standardisation0 tùy chọn] --> sep["Separators: tách cụm<br/>and/with → dấu phẩy; due to → dấu gạch đứng"]
  sep --> ti[TimeIntervals: nhận dạng khoảng thời gian]
  ti --> std1[Standardisation1: trạng thái Acute/Chronic/Congenital/Sequel, ngày…]
  std1 --> std2[Standardisation2: chuẩn hóa từ vựng]
  std2 --> dict[Tra Dictionary theo năm mã hóa]
  dict --> coded{Mọi cụm<br/>đã mã hóa?}
  coded -- không --> todo1[Ghi To-do 'not coded'<br/>→ Reject]
  coded -- có --> lineDone
  parseCodes --> lineDone[Dòng xong]
  lineDone --> loop
  loop -- hết dòng --> interval[Xử lý khoảng thời gian/trạng thái:<br/>AffectedByInterval/AffectedByStatus]
  interval -- lỗi & IntervalReject --> rej1[Reject 'by interval']
  interval --> subst[IcdSubstitution: Before / USCreated]
  subst --> cons[Kiểm tra nhất quán NCIC<br/>giới, tuổi, bệnh hiếm, UC-use]
  cons -- không nhất quán --> rej2[Consistency reject / hỏi người dùng]
  cons --> muse[MUSE: chọn UCOD<br/>GP/Rule1/2/3 → A,B,C,D,E,F]
  muse -- không chọn được --> rej3[Reject MCodingManager003a]
  muse -- Maybe --> may[AcmeMayBe → To-do]
  muse --> ucChk{UCOD hợp lệ làm UC?<br/>MoD khớp?}
  ucChk -- không --> rej4[Reject / cảnh báo]
  ucChk --> ch20{UCOD ∈ V01–Y98?}
  ch20 -- có --> mi[Chọn main injury theo injury_rank]
  ch20 -- không --> flags
  mi --> flags[Reject theo cờ RejectB*/RejectI*<br/>văn bản ở comments/free text/surgery/…]
  flags --> mc[Mã nhiều nguyên nhân cho thống kê<br/>tối đa 8 mã/dòng]
  mc --> save([Lưu: UCCode, MainInjury, Status, Reject,<br/>SelectedCodes, SubstitutedCodes, AcmeCodes, MultipleCodes, ToDoList])
```

Ghi chú độ tin cậy: thứ tự `Std0 → Separators → TimeIntervals → Std1 → Std2 → Dictionary` dựa trên
nhãn nhật ký `MLog057, MLog009, MLog010, MLog008, MLog018, MLog019` và Manual chương 7 – **[SL] Trung
bình**; cần xác nhận bằng nhật ký batch có bật “Standardisation tracing” (ca GM-STD-*).
Vị trí bước reject theo cờ B*/I* (trước hay sau MUSE) **[CXĐ]**.

## 5. Mô hình trạng thái bản ghi – [KC] giá trị, [SL] chuyển trạng thái

```mermaid
stateDiagram-v2
  [*] --> Initial: tạo bản ghi (MannerOfDeath=0, Reject=No, Coding=Automatic)
  Initial --> Final: mã hóa thành công
  Initial --> Rejected: không chọn được UC / lỗi interval / nhất quán / cờ reject
  Rejected --> Final: mã hóa viên sửa & Recode
  Rejected --> Final: Edit Underlying Cause (Coding=Manual)
  Final --> Final: Recode
  Final --> Initial: Erase medical part
  Rejected --> Initial: Erase medical part
  Final --> Rejected: Coder reject (Reject=Coder)
  note right of Final: CoderReject = "Do not recode in batch processing"
```

Trường liên quan: `Status` (Initial/Final/Rejected…), `Reject` (No/…/Coder/MayBe), `Coding`
(Automatic/Manual), `CoderReject`. Tập giá trị đầy đủ của `Status`/`Reject` **[CXĐ]** – thu thập từ VM.

## 6. Sơ đồ thực thể – liên kết (ERD) – [KC] cột, [SL] khóa

```mermaid
erDiagram
  LOT_IDENT ||--o{ LOT_MEDCOD : "CertificateKey"
  LOT_IDENT {
    string CertificateKey PK
    datetime LastChange
    datetime DateBirth
    datetime DateDeath
    string Age
    string Sex
    int MannerOfDeath
    string UCCode
    string MainInjury
    string Status
    string Reject
    string Coding
    string CodingVersion
    string CodingFlags
    string SelectedCodes
    string SubstitutedCodes
    string ErnCodes
    string AcmeCodes
    string MultipleCodes
    text ToDoList
    string CoderReject
    string RecentSurgery
    datetime DateOfSurgery
    datetime DateOfInjury
    string PlaceOfOccurrence
    string ActivityCode
    string Pregnancy
    string Stillbirth
    string CertImage
  }
  LOT_MEDCOD {
    string CertificateKey FK
    int LineNb
    string TextLine
    string CodeLine
    string IntervalLine
    string CodeOnly
    string LineCoded
  }
  DICTIONARY {
    string DiagnosisText
    string Icd1
    string IcdC
    string Icd2
    string Icd3
    string MuseFlags
    int YearStart
    int YearEnd
  }
  VALID_ICD {
    string Icd PK
    int Asterisk
    int AffectedByInterval
    int AffectedByStatus
  }
  NCIC {
    int ncicId PK
    string Icd
    string Sex
    int LowerAgeLimit
    int UpperAgeLimit
    string RareDisease
    string UnderlyingCauseUse
  }
  SUBST {
    string IcdIn
    string IcdOut1
    string Type
  }
  STD_RULE {
    string MainKey
    string Rank
    string FilterIn
    string FilterOut
    string ActionVar
  }
  DICTIONARY }o--|| VALID_ICD : "Icd1"
  NCIC }o--|| VALID_ICD : "Icd"
  SUBST }o--|| VALID_ICD : "IcdIn/IcdOut1"
```

Mỗi **lô (lot)** là một cặp bảng `<TênLô>Ident` + `<TênLô>MedCod` (quan sát: `TestIdent/TestMedCod`,
`tmpIrisIdent/tmpIrisMedCod`, mẫu `aaareferenceIdent/aaareferenceMedCod`) – **[KC]** cấu trúc;
**[SL] Cao** cơ chế tạo lô bằng sao chép mẫu `aaareference*`. CSDL Access không khai báo quan hệ
khóa ngoại – ràng buộc nằm trong ứng dụng.

## 7. Quan hệ module ↔ dữ liệu (ma trận CRUD) – [SL]

| Module | Certificates | Dictionary | Std*/Sep/TI | ValidIcd | NCIC | Subst | MUSE spec | injury_rank |
|---|---|---|---|---|---|---|---|---|
| Nhập liệu | CRU | – | – | R | – | – | – | – |
| Nhập/xuất XML | CR | – | – | – | – | – | – | – |
| Mã hóa văn bản | RU | R | R | R | – | – | – | – |
| Kiểm tra nhất quán | RU | – | – | R | R | R | – | – |
| MUSE | R (mã) | – | – | – | – | – | R | – |
| Main injury | RU | – | – | – | – | – | – | R |
| Bảo trì từ điển (Developer) | – | CRUD | CRUD | R | CRUD | – | – | – |
| Batch | RU | R | R | R | R | R | R | R |
