# Golden master và công cụ so sánh

| Tệp | Nội dung |
|---|---|
| `cases.json` | 27 ca L0 tự soạn (GP, Rule 1–3, A, B, C, F, khoảng thời gian, ngoại sinh, main injury, reject, nhất quán, release notes Y2021S2). Mỗi ca có `rule_ids`, `expected` (kỳ vọng chuyên gia, nguồn, độ tin cậy) và `iris_observed` (để trống, điền sau khi chạy Iris). |
| `harness/gm.py` | Công cụ dòng lệnh, chỉ dùng thư viện chuẩn Python. |
| `harness/tests/test_gm.py` | Kiểm thử đơn vị của công cụ (`python3 -m unittest discover -s harness/tests`). |

## Cách dùng

```bash
# 1. Sinh XML nhập vào Iris (đã kiểm hợp lệ theo IrisExchange.xsd gốc)
python3 harness/gm.py to-xml cases.json -o gm.xml --date-format %d/%m/%Y --manner-map manner.json

# 2. Sau khi Iris chạy batch trong VM: xuất bảng kết quả của lô
mdb-export Iris-Certificates.mdb GM_20270115Ident > ident.csv
python3 harness/gm.py normalize ident.csv -o iris.jsonl

# 3. So sánh với hệ thống mới (candidate.jsonl cùng định dạng) và với kỳ vọng chuyên gia
python3 harness/gm.py compare iris.jsonl candidate.jsonl --cases cases.json --report report.json
```

`manner.json` ánh xạ hoàn cảnh tử vong (`disease`, `accident`, …) sang mã số Iris; **bắt buộc**, thiếu ánh xạ thì `to-xml` báo lỗi (mã 2) chứ không tự thay. Mã số phải xác định ở lần
chạy đầu** (giả thuyết mở, xem `../05-dac-ta-nghiep-vu.md` §9). Định dạng ngày nhập XML cũng chưa được xác nhận.

Mã thoát của `compare`: `0` không có khác biệt (kể cả đối chiếu kỳ vọng chuyên gia khi có `--cases`), `1` có khác biệt, `2` dữ liệu vào lỗi (ví dụ trùng `id`). Khác biệt UC/main injury/mã nhiều nguyên nhân được so cả khi hai bên cùng reject hoặc maybe.
