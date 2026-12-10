# 06. Danh mục chức năng, giao diện, đầu vào – đầu ra

Nguồn: tệp giao diện (≈1 288 khóa, nhóm theo tiền tố form – E-042), Manual 5.8.1 (E-020), cấu hình
(E-031). Cột **Hành vi ngoại lệ** chỉ ghi điều có thông báo tương ứng trong tệp giao diện.

## 1. Bản đồ màn hình (số khóa giao diện = độ phức tạp tương đối)

| Màn hình (form) | Khóa | Chức năng |
|---|---:|---|
| `frmCertificateInternational` | 177 | Màn hình chính: nhập/sửa giấy chứng tử theo mẫu quốc tế WHO, điều hướng bản ghi, menu File/Mode/Lot/Coding/Tools/About |
| `frmOptions4` | 159 | Tùy chọn: General, Checks, User, Certificate DB, Table DB, Coding, MMDS, mật khẩu |
| `frmDictionary` | 64 | Công cụ từ điển (tra cứu; bản Developer có mật khẩu để sửa) |
| `frmStandardization` | 55 | Duyệt/sửa luật chuẩn hóa |
| `frmNcicBrowser` | 50 | Duyệt/sửa bảng NonConsistentIcdCodes |
| `frmInputLot` | 40 | Chọn/lọc lô (theo Status, Reject, AcmeMayBe, CoderReject) |
| `frmBatchProgress5` | 34 | Batch processing |
| `frmBatchStatistics`, `frmLotStatistics` | 28, 18 | Thống kê lô |
| `frmImport` | 18 | Nhập XML + nhật ký nhập (in, lưu .txt, xóa) |
| `frmAcmeBrowser`, `frmModifyAcmeCodes` | 16, 8 | Xem/sửa chuỗi mã đầu vào MUSE (“ACME direct coding”) |
| `frmExplain` | 15 | Giải thích mã hóa (tab Iris, tab Main injury) |
| `frmTranslation` | 14 | Hỗ trợ dịch thuật ngữ |
| `frmImage` | 11 | Xem ảnh giấy chứng tử |
| `frmMultiCodes`, `frmMultipleCodeBrowser` | 10, 8 | Lưới nhiều mã (1a–1e, II, ≤8 mã/dòng) |
| `frmInterval` | 10 | Định nghĩa khoảng thời gian/trạng thái (Ctrl+T) |
| `frmMainInjury` | 6 | Chọn main injury (Ctrl+M) |
| `frmFind`, `frmFindRecordType` | 8, 6 | Tìm bản ghi theo khóa/Status/Reject |
| `frmFixedComments`, `frmCodeExtensions`, `frmInputBox`, `frmProcessProgress`, `frmSplashScreen` | – | Phụ trợ |

## 2. Danh mục chức năng (F)

| Mã | Chức năng | Đầu vào | Đầu ra | Hành vi ngoại lệ (thông báo) |
|---|---|---|---|---|
| F-01 | Tạo/mở/đóng lô | Tên lô | Cặp bảng `<Lot>Ident/MedCod` | Tạo thất bại; tên rỗng; định dạng lô không tương thích phiên bản |
| F-02 | Nhập giấy chứng tử (chế độ Văn bản / Mã / Chỉ nhập liệu) | Trường ở [04](04-mo-hinh-du-lieu.md) §1 | Bản ghi `Initial` | DE-01…DE-08 |
| F-03 | Mã hóa lại một giấy (Ctrl+Shift+C) | Bản ghi | UC, MI, mã, Status | DE-09; lỗi khi mã hóa UC (MCertificate024) |
| F-04 | Chạy MUSE trên mã hiển thị (Ctrl+U) | Mã các dòng | UC + giải thích | – |
| F-05 | Sửa UCOD thủ công (Ctrl+E) | Mã ICD-10 hợp lệ | `Coding=Manual` | Mã không hợp lệ / không dùng làm UC |
| F-06 | Coder reject | Bản ghi | `Reject=Coder` | – |
| F-07 | Giải thích mã hóa | Bản ghi | Văn bản giải thích (Selected/Substituted/Icd codes (Acme1Input)/Multiple codes) | Tắt khi `DisableLog` |
| F-08 | Xóa / khôi phục phần y khoa | Bản ghi | Status `Initial` / trạng thái đã lưu | – |
| F-09 | Main injury tự động/thủ công | UC chương XX, mã chương XIX | `MainInjury` | MI-01…MI-05 |
| F-10 | Lưới nhiều nguyên nhân (MC) | – | `MultipleCodes` | >8 mã/dòng |
| F-11 | Khoảng thời gian/trạng thái (Ctrl+T) | Dòng | `IntervalLine`, trạng thái | INT-01…INT-03 |
| F-12 | Batch processing (giao diện) | Phạm vi bản ghi/lô, tùy chọn | Cập nhật lô, nhật ký, thống kê | BAT-01 |
| F-13 | Batch dòng lệnh | `lname`, `year`, `-n`, `-r` | Mã thoát 0–9 | 2,4,5,6,7,8,9 |
| F-14 | Xuất một giấy / cả lô XML | Bản ghi/lô | `IrisExchange.xml` | – |
| F-15 | Nhập XML | Tệp XML theo XSD | Bản ghi mới, nhật ký nhập | “not a valid Iris file”, lô không tồn tại, bảng tạm rỗng |
| F-16 | Tìm bản ghi, “Next reject”, “Save and next reject” | Tiêu chí | Điều hướng | Đầu/cuối lô |
| F-17 | Công cụ từ điển (thường/Developer) | Văn bản, wildcard `*` `?`, vị trí khớp (Anywhere/Start/End/Whole), tiền xử lý Std1/Std2 | Danh sách mục | Mật khẩu Developer |
| F-18 | Bảo trì Standardisation, NCIC | Luật | Bảng Tables | Chồng chéo bản ghi NCIC cùng mã (MNonConsistentIcdCodes012) |
| F-19 | Tùy chọn & kết nối CSDL | [04](04-mo-hinh-du-lieu.md) §5 | `user.config` | Không kết nối được Tables/Certificates (MStatus006–008) |
| F-20 | Đa người dùng | CSDL chia sẻ | Phát hiện thay đổi đồng thời | “Another user is working on this record/lot…” |
| F-21 | Ảnh giấy chứng tử | `UserPath1` | Hiển thị | – |
| F-22 | In màn hình (Ctrl+D), in nhật ký | – | Bản in/PDF | Lỗi in |
| F-23 | Ghi chú cố định | `EnableFixedComments` | Comments chọn sẵn | – |
| F-24 | Giao diện đa ngôn ngữ | `.properties` (`UserString1`) | Nhãn giao diện | – |

## 3. Vai trò người dùng [KC tồn tại mật khẩu; SL quyền]

| Vai trò | Mật khẩu | Quyền suy luận |
|---|---|---|
| EntryOnly | `PswEntryOnly` | Chỉ nhập liệu (“Data entry, no coding”) |
| Coder | `PswCoder` | Nhập + mã hóa + reject |
| Admin | `PswAdmin` | + Tùy chọn, CSDL |
| Hyper | `PswHyper` | Quyền cao nhất [CXĐ] |
| Maintenance | `MaintenancePwd` | Sửa từ điển/bảng (Developer) |

## 4. Đầu ra chuẩn hóa dùng để so sánh tương đương

Mỗi giấy chứng tử sau xử lý được quy về bộ **OUT** (dùng trong [08](08-kiem-thu-tuong-duong.md)):

| Trường | Nguồn Iris | Bắt buộc khớp |
|---|---|---|
| `uc` | `UCCode` | **Có** (chỉ số chính) |
| `main_injury` | `MainInjury` | Có khi UC ∈ chương XX |
| `status`, `reject` | `Status`, `Reject` | Có (theo lớp: chấp nhận / reject / maybe) |
| `multiple_codes` | `MultipleCodes` | Có (so sánh tập, rồi so sánh theo dòng) |
| `acme_input` | `AcmeCodes` | Khuyến nghị (giúp khoanh vùng lỗi: mã hóa văn bản hay chọn UC) |
| `substituted` | `SubstitutedCodes` | Khuyến nghị |
| `todo` | `ToDoList` | Không (văn bản tự do) – chỉ so sánh có/không |
