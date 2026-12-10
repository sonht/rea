# 10. Sổ đăng ký bằng chứng

## 1. Thang đánh giá

| Trạng thái | Định nghĩa | Được dùng để cài đặt? |
|---|---|---|
| **[KC] Đã kiểm chứng** | Quan sát trực tiếp trong hiện vật hoặc văn bản chính thức | Có |
| **[SL] Suy luận có căn cứ** | Từ ≥ 2 bằng chứng độc lập hoặc quy tắc WHO; chưa quan sát hành vi Iris | Có, kèm ca kiểm chứng bắt buộc trước nghiệm thu |
| **[CXĐ] Chưa xác định** | Thiếu bằng chứng | Không; chỉ là giả thuyết |

| Mức tin cậy | Tiêu chí |
|---|---|
| Cao | Nguồn chính thức hoặc hiện vật, không mâu thuẫn |
| Trung bình | Suy luận nhất quán từ nhiều nguồn, còn chi tiết chưa quan sát |
| Thấp | Một nguồn gián tiếp, hoặc mâu thuẫn tiềm ẩn |

## 2. Hiện vật đầu vào (băm SHA-256)

| Tệp | SHA-256 |
|---|---|
| `Iris-V5.8.1-Y2021S2.msi` | `069f4a80de0cbd6296bbe8e350e7c1b387c2c626a99870092dfc7c4ee1616a97` |
| `release-notes-iris-muse-v5.8.1-y2021s2.pdf` | `3692d07853d04b0a6301ce690c4af97d88ba5b8d1205f54ce2898c62b508f36a` |
| `Iris.exe` (16 ký tự đầu) | `12795bcf4ac8a3e2…` |
| `Muse291.dll` (16 ký tự đầu) | `96eeba0b248591f2…` |
| `Iris-Tables-V5.8-Y2021S3.mdb` | `b94d788dc0aa0452fc3814054c4325df04cc997ea3617ea0899174fbf0fc3a11` |
| `Iris-Certificates-V5.8-Y2021S1.mdb` | `176a3757fc5bd471955464c94fad2a048a90e499c4286280ec829b0a55c0769d` |
| `specV2021SR30-Codes.csv` | `fa562790ec20e4c6ff9f638b27d78ce18638d2817468c57414d4beab3ed86d62` |
| `specV2021SR30-Muse.csv.DES` | `6558ac2b4c588f9841fd3eedc552490584c12315265e97e1a6039b41f413428d` |
| `injury_rank-Y2021S1.csv` | `febe44b25730e0dec868f8c949fc20fde141e6d8f9cfb586093ad3bde4ccaed2` |
| `Reasonid-Y2021S3.csv` | `647ade9fef40d0a98f46af340768f60b05fbccf30a3658e43ac27da7a14b2ed0` |

## 3. Danh mục bằng chứng

| Mã | Nguồn | Phương pháp (chỉ đọc) | Nội dung chính | Mức |
|---|---|---|---|---|
| E-001 | MSI bảng `Control`, `Dialog` | `msiinfo export` | Không có EULA; chỉ cảnh báo bản quyền mặc định | Cao |
| E-002 | *Terms and conditions for downloading* (trang đầu Iris User Reference Manual V5.5.0S1, dimdi.de) | Đọc web | § 1 phạm vi dùng; § 2 cấm reverse engineering; § 4 quyền WHO | Cao (bản 5.5; bản hiện hành cần đối chiếu – E-004) |
| E-003 | BfArM FAQ Iris – General information | Đọc web | Miễn phí, không giấy phép, phải chấp nhận điều kiện tải | Cao |
| E-004 | BfArM Iris downloads | Đọc web | Danh mục phát hành, điều khoản PDF ngày 01/12/2025 (chưa đọc được) | Cao |
| E-005 | MSI `_SummaryInformation`, `Property`, `File`, `Directory`, `CustomAction`, `_VsdLaunchCondition` | `msiinfo`, `msiextract` | Phiên bản, mã sản phẩm, WiX 3.11, .NET 4.0+, danh mục tệp | Cao |
| E-006 | Release notes Iris/MUSE Y2021S2 (26/02/2021) | `pdftotext` | U129, DS T88x–Y58/Y59/U129, SMP P359→U109, linkage COVID→U109, xóa S729 DS Y839, reject U129, danh sách xem lại thủ công | Cao |
| E-010 | VERSIONINFO các PE | `pefile` (chỉ tài nguyên phiên bản) | FileVersion, Company, Copyright; Authenticode có/không | Cao |
| E-020 | Iris User Reference Manual V5.8.1S1 (26/04/2021), bản lưu công khai tại Emilia-Romagna | Đọc web (≈ 100 000/120 000 ký tự) | Yêu cầu hệ thống, CSDL hỗ trợ, trường nhập liệu, menu, batch, dòng lệnh và mã thoát, từ điển, main injury | Cao (chương 5–8 chưa đọc được) |
| E-030 | `Iris-Certificates` lược đồ | `mdb-schema`, `mdb-count` | Bảng `<Lot>Ident/MedCod`, 45 + 7 cột | Cao |
| E-031 | `Iris.exe.config` | Đọc XML | 98 tham số mặc định; giá trị mật khẩu đã lược bỏ | Cao |
| E-032 | `IrisExchange.xsd` | Đọc XSD | Cấu trúc XML trao đổi | Cao |
| E-033 | `Iris-Tables` – Dictionary, Separators, Standardisation*, TimeIntervals* | `mdb-schema`, thống kê nhóm | Cột, số dòng, cú pháp luật regex, phân bố `MuseFlags` | Cao (cấu trúc) |
| E-034 | `Iris-Tables` – ValidIcdCodes, NonConsistentIcdCodes | như trên | Cờ dấu sao/interval/status; phân bố giới/tuổi/hiếm/UC-use | Cao (cấu trúc), TB (mã hóa tuổi) |
| E-035 | `Iris-Tables` – IcdSubstitution | như trên | Type Before/USCreated, Origin | Cao |
| E-036 | `specV2021SR30-Codes.csv` | Đọc tiêu đề + thống kê | Cột và phân bố terminal/UC-use/created | Cao |
| E-040 | `UserInterfaceEnglish…properties` – nhóm `MDataEntry`, `MCertificate`, `MCodingManager*`, `MNonConsistentIcdCodes`, `MReject*`, `MImport`, `MBatchProcess`, `MPregnancy`, `MPlaceOfOccurence`, `MActivityCode` | Đọc văn bản | Thông báo kiểm tra, reject, miền giá trị | Cao |
| E-041 | như trên – nhóm `MLog001…058`, `MTimeInterval` | Đọc văn bản | Các bước pipeline và vết nhật ký | Cao (tồn tại), TB (thứ tự) |
| E-042 | như trên – nhóm `frm*`, `MAcmeType*` | Đọc văn bản, đếm khóa | Danh mục màn hình; định nghĩa 17 kiểu quan hệ bảng quyết định | Cao |
| E-050 | WHO ICD-10 Tập 2, mục 4.1–4.2 (quy tắc chọn UCOD) | Tài liệu chuẩn công khai | GP, Rule 1–3, A–F | Cao (chuẩn); TB (cách Iris cài) |
| E-051 | ISTAT, *Rivista di statistica ufficiale* 1/2018, bài 3 (Decision Table Editor) | Đọc web | Loại bảng NCHS A–H, kiểu quan hệ, thứ tự Step 1/Step 2 | Cao |
| E-052 | BfArM – trang Iris software | Đọc web | MUSE từ Iris 5; MMDS ở Iris 1–4; module Dictionary/Standardisation | Cao |

## 4. Nguồn web

- BfArM FAQ Iris: https://www.bfarm.de/EN/Code-systems/_FAQ/Iris-Institute/General-information/faq-liste.html
- BfArM Iris software: https://www.bfarm.de/EN/Code-systems/Collaboration-and-projects/Iris-Institute/Iris-software/_node.html
- BfArM Iris downloads: https://bfarm.de/EN/Code-systems/Collaboration-and-projects/Iris-Institute/Iris-downloads/_node.html
- Điều khoản tải (Manual 5.5.0S1): https://www.dimdi.de/dynamic/.downloads/iris-institute/manuals/iris-user-reference-manual-v5-5-0s1.pdf
- Manual 5.8.1S1 (bản lưu Emilia-Romagna): https://salute.regione.emilia-romagna.it/siseps/sanita/rem/files/manuale-di-codifica-automatica-iris-v5-8-1s1.pdf
- ISTAT RSU 1/2018 bài 3: https://www.istat.it/it/files//2021/03/RSU_1-2018_Article_3.pdf

## 5. Thao tác **không** thực hiện (để kiểm toán)

- Không decompile/disassemble bất kỳ assembly nào của Iris/MUSE; không chạy REA `inspect_managed_artifact`,
  Ghidra, ILSpy, dnSpy trên các tệp này.
- Không giải mã `specV2021SR30-Muse.csv.DES`; không giải mã `MaintenancePwd`, `UserRights`.
- Không thực thi `Iris.exe` (không có môi trường Windows).
- Không sao chép nội dung bảng vào repo.
