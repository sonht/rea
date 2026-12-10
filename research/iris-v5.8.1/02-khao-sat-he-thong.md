# 02. Khảo sát hệ thống

Mọi dữ kiện trong tệp này là **[KC]** trừ khi ghi khác; mã E-xxx tra ở [10](10-so-dang-ky-bang-chung.md).

## 1. Bộ cài

| Thuộc tính | Giá trị | E |
|---|---|---|
| Định dạng | Windows Installer (OLE Compound File), codepage 1252, Schema 200 | E-005 |
| Công cụ tạo | Windows Installer XML Toolset (WiX) 3.11.1.2318 – chuyển đổi từ dự án Visual Studio Setup (thuộc tính `VSD*`, CustomAction `MSVBDPCADLL`) | E-005 |
| ProductName / Version | `Iris5.8.1` / `5.8.1` | E-005 |
| Manufacturer | `Iris Core Group` | E-005 |
| ProductCode / UpgradeCode | `{ABFBDDD6-8229-455F-AEDD-3ACC6A020CEE}` / `{38CCCE53-DDF2-4826-B9E1-0034202703DC}` | E-005 |
| Ngày tạo | 07/05/2021 | E-005 |
| Điều kiện cài | .NET Framework v4.0 Client trở lên (`VSDFrameworkVersion`), `ALLUSERS=2` | E-005 |
| Thư mục đích | `[ProgramFilesFolder]\Iris5.8.1` (Manual khuyến nghị **không** cài vào `Program Files (x86)` vì cần ghi CSDL) | E-005, E-020 |
| Lối tắt | Desktop + Start menu (tên thư mục hệ thống tiếng Pháp → bộ cài build trên Windows tiếng Pháp) | E-005 |
| EULA | Không có | E-001 |

**Nhận xét phiên bản [KC]:** tên tệp là *Y2021S2* nhưng bên trong là `Iris-Tables-V5.8-Y2021S3.mdb`,
`Reasonid-Y2021S3.csv` và `specV2021SR30`. Release notes ghi “MUSE file specV2021SR30”. Phải dùng tổ hợp
này làm định danh đối tượng tham chiếu.

## 2. Thành phần tệp

| Tệp | Kích thước | Loại | Phiên bản | Vai trò | Nguồn gốc |
|---|---:|---|---|---|---|
| `Iris.exe` | 3 510 272 | PE32 .NET (GUI), không ký số | 5.8.1.14907 | Ứng dụng chính: giao diện WinForms, quản lý lô, mã hóa văn bản, kiểm tra nhất quán, gọi MUSE | Iris Core Group |
| `Iris.exe.config` | 10 146 | XML | – | Cấu hình người dùng mặc định (`Iris.Properties.Settings`), runtime .NET 4.5.2 | – |
| `Muse291.dll` | 475 648 | PE32 .NET DLL | 1.0.0.0 (Product “Muc”) | MUSE 2.9.1 – Multicausal and Unicausal Selection Engine | Destatis 2018 |
| `spec/specV2021SR30/specV2021SR30-Muse.csv.DES` | 12 581 400 | Nhị phân (mã hóa) | SR30 | Bảng quyết định MUSE (nhân quả, sửa đổi, maybe…) **đã mã hóa** | Iris Institute |
| `spec/specV2021SR30/specV2021SR30-Codes.csv` | 1 003 076 | CSV `;`, Latin-1 | SR30 | Danh mục mã hợp lệ cho MUSE: 16 472 dòng | Iris Institute |
| `Iris-Tables-V5.8-Y2021S3.mdb` | 9 302 016 | Access JET4 | Y2021S3 | Bảng phụ thuộc ngôn ngữ: Dictionary, Standardisation, NCIC, ValidIcdCodes… | Iris Institute |
| `Iris-Certificates-V5.8-Y2021S1.mdb` | 487 424 | Access JET4 | Y2021S1 | CSDL giấy chứng tử (mẫu rỗng + lô `Test` 4 bản ghi) | Iris Institute |
| `IrisExchange.xsd` | 3 898 | XSD | – | Lược đồ XML nhập/xuất giấy chứng tử | – |
| `injury_rank-Y2021S1.csv` | 9 689 | CSV `;` | Y2021S1 | Xếp hạng tổn thương để chọn *main injury* (1 180 mã) | – |
| `Reasonid-Y2021S3.csv` | 87 380 | CSV `;` | Y2021S3 | 1 569 lý do “Maybe” (giải thích quan hệ nhân quả có điều kiện) | – |
| `UserInterfaceEnglishV5.8-Y2021S1.properties` | 61 825 | UTF-8 BOM, `key=value` | – | Chuỗi giao diện (≈1 288 khóa); cũng phát hành công khai mục *Interfaces* | – |
| `App.ico` | 43 302 | ICO | – | Biểu tượng | – |

### Thư viện phụ thuộc bên thứ ba

| Tệp | Phiên bản | Vai trò suy luận | Mức |
|---|---|---|---|
| `Npgsql.dll` | 3.0.8 | Kết nối PostgreSQL | [KC] tồn tại; [SL] dùng cho CSDL PostgreSQL (Manual liệt kê) – Cao |
| `MySql.Data.dll` | 8.0.17 | Kết nối MySQL | như trên – Cao |
| `Oracle.ManagedDataAccess.dll` | 4.121.1.0 | Kết nối Oracle | như trên – Cao |
| (hệ thống) Jet OLEDB 4.0 | – | Access mặc định (`TableProvider=Microsoft.Jet.OLEDB.4.0`) | [KC] – Cao |
| `DocumentFormat.OpenXml.dll` | 2.5 | Xuất/nhập Excel/Word | [SL] – Trung bình |
| `PdfSharp.dll` | 1.32 | Xuất/in PDF (nhật ký nhập, thống kê) | [SL] – Trung bình |
| `Renci.SshNet.dll` | 2016.1.0 | SSH/SFTP | [CXĐ] – chưa thấy chức năng tương ứng trong giao diện; có thể dùng truyền tệp tới máy chủ. Thấp |
| `IronPython.dll`, `Microsoft.Scripting.dll`, `Microsoft.Dynamic.dll` | 2.7.4 / 1.1.0.21 | Bộ thông dịch Python nhúng | [CXĐ] – có thể phục vụ kịch bản người dùng hoặc trong MUSE. Thấp |

## 3. Công nghệ và kiến trúc tổng quát

| Khía cạnh | Kết luận | Mức |
|---|---|---|
| Ngôn ngữ/nền tảng | .NET Framework 4.5.2, CIL 32-bit (PE32 Intel 80386), WinForms (khóa giao diện `frm*`, `cbx*`, `rdb*`, `gbx*`) | [KC] Cao |
| Kiểu ứng dụng | Desktop đơn khối, chạy cục bộ; hỗ trợ nhiều người dùng đồng thời trên CSDL chia sẻ (thông báo “Another user is working on this record…”) | [KC] Cao |
| Lưu trữ | 2 CSDL tách biệt: **Tables** (tri thức) và **Certificates** (dữ liệu nghiệp vụ). Hỗ trợ Access, MSSQL, Oracle, PostgreSQL, MySQL, OLEDB khác | [KC] Cao |
| Bộ máy chọn UCOD | MUSE – thư viện .NET riêng, nạp bảng `spec*-Muse.csv.DES` + `spec*-Codes.csv`; cấu hình `MuseUserOptions.xml` (biến môi trường `MUSE_CONFIG_PATH`) | [KC] Cao |
| Di sản MMDS | Giao diện còn tùy chọn `Micar200.exe`, `Acme.exe`, “Store last set of MMDS files”, thông báo “Launching Micar/Acme…” → mã nguồn còn đường chạy MMDS (Iris 4) | [KC] chuỗi tồn tại; [SL] không dùng mặc định ở 5.8 – Trung bình |
| Giao thức giao tiếp | Không có dịch vụ mạng riêng. Giao tiếp = kết nối CSDL (OLEDB/ADO.NET), tệp XML `IrisExchange`, dòng lệnh `Iris.exe lname=…` + mã trả về | [KC] Cao |
| Bảo mật | Mật khẩu theo vai trò (`PswAdmin`, `PswCoder`, `PswEntryOnly`, `PswHyper`), `MaintenancePwd` và `UserRights` lưu dạng mã hóa/Base64 trong config; `EntryLevel=Admin` | [KC] tồn tại; thuật toán mã hóa **không phân tích** |
| Tệp thực thi không ký số | `Iris.exe`, `Muse291.dll` không có Authenticode | [KC] |

## 4. Dữ liệu kèm theo – thống kê tổng hợp

| Bảng/tệp | Số dòng | Ghi chú cấu trúc |
|---|---:|---|
| `Dictionary` | 7 269 | Văn bản chẩn đoán (tiếng Anh) → `Icd1` (+`IcdC`, `Icd2`, `Icd3`), `MuseFlags` (TR 62, RH 8, P 7, nRH 5, nTR 4, EM 4, TH 3, MET 2, A 1), hiệu lực `YearStart..YearEnd` |
| `DictionaryDT` | 7 161 | Cùng cấu trúc; cột `FixForDT/DesignedByDT` → bản phục vụ Decision Table team [SL] |
| `ValidIcdCodes` | 14 851 | `Asterisk` (752 mã dấu sao), `AffectedByInterval` (3 087), `AffectedByStatus` (4 404) |
| `NonConsistentIcdCodes` | 10 707 | Kiểm tra giới (`Sex`, `SexConsistency`), tuổi (`LowerAgeLimit/UpperAgeLimit`, `AgeConsistency` M/C), bệnh hiếm (`RareDisease` 185), **không dùng làm UCOD** (`UnderlyingCauseUse=N`: 2 451) |
| `IcdSubstitution` | 224 | `Type` ∈ {`Before` 112, `USCreated` 112}; `Origin` “US created codes 2007/2008” |
| `Separators` / `Standardisation0/1/2` / `TimeIntervals` / `TimeIntervals_Ref` | 8 / 2 / 11 / 509 / 84 / 28 | Luật biểu thức chính quy (FilterIn → FilterOut/ActionVar), sắp xếp theo `MainKey`,`Rank` |
| `specV2021SR30-Codes.csv` | 16 472 | `terminal` (14 852 mã lá), `underlyingCauseUse` (8 225 được làm UCOD), `usCreated` (4 146 mã tạo thêm kiểu NCHS, mỗi mã có `nonCreatedCode` để quy về ICD-10 chính thức) |
| `injury_rank-*.csv` | 1 180 | Mã chương XIX → hạng 1–13 (có hạng con 1a–1f) |
| `Reasonid-*.csv` | 1 569 | Mã lý do → câu điều kiện (“Suba must be…”, “Addr cannot be…”) |

## 5. Những gì chưa khảo sát được và lý do

| Hạng mục | Lý do | Cách bù |
|---|---|---|
| Cấu trúc lớp/hàm, thuật toán trong `Iris.exe`, `Muse291.dll` | Cấm dịch ngược | Đặc tả từ quy tắc WHO + kiểm thử hộp đen |
| Nội dung bảng quyết định MUSE | Tệp mã hóa; cấm giải mã | Nguồn hợp pháp: bản PDF “multicausal rules” BfArM phát hành, Decision Table Editor của ISTAT, xin Iris Institute, hoặc tự xây |
| `MuseUserOptions.xml` | Sinh lúc chạy, không có trong MSI | Thu khi chạy Iris trong VM |
| Hành vi thực thi, hiệu năng | Không có Windows | VM – [08](08-kiem-thu-tuong-duong.md) |
