
# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| ----------- | ----------------------- | ---------------------------- | --------------------------- |
| 1. Xem suất chiếu | `sub_choice` (1 hoặc 2) | Danh sách suất chiếu theo định dạng `<mã> \| <giờ> \| <tên phim> \| <số ghế> ghế trống` (hoặc `Hết vé`), kèm `(xếp xong sau <k> lượt)` | `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| 2. Thêm suất | `code`, `film`, `time_text`, `seats_text` (chuỗi) | `"Đã thêm suất <mã>"` | `Lỗi: Mã suất trống hoặc đã có: <mã>`<br>`Lỗi: Tên phim không được để trống`<br>`Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>`Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3. Đặt vé | `code`, `qty_text` (chuỗi) | `"Đặt vé thành công. Còn <k> ghế"` | `Lỗi: Không có suất <mã>`<br>`Lỗi: Số vé phải từ 1 đến 10`<br>`Lỗi: Suất <mã> chỉ còn <k> ghế` |
| 4. Thoát | — | `"Tạm biệt!"` rồi kết thúc | (không có) |
| Menu chính sai | lựa chọn ngoài 1-4 | Menu in lại | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

```
shows = make_shows()                     # 5 suất chiếu mẫu
lặp vô hạn:
    in menu chính
    choice = đọc lựa chọn (1-4)
    nếu choice == "1":
        in menu phụ (1. Theo giờ chiếu, 2. Theo ghế trống)
        sub_choice = đọc "Xếp theo (1-2): "
        nếu sub_choice == "1":
            rows, passes = sort_shows(shows, "gio")
            in các dòng suất chiếu và "(xếp xong sau <k> lượt)"
        ngược lại nếu sub_choice == "2":
            rows, passes = sort_shows(shows, "ghe")
            in các dòng suất chiếu và "(xếp xong sau <k> lượt)"
        ngược lại:
            in "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2."
    nếu choice == "2":
        code = đọc "Mã suất: "
        film = đọc "Tên phim: "
        time_text = đọc "Giờ chiếu (HH:MM): "
        seats_text = đọc "Số ghế trống: "
        try:
            add_show(shows, code, film, time_text, seats_text)
            in "Đã thêm suất <mã>"
        ngoại lệ ValueError:
            in "Lỗi: <thông báo>"
    nếu choice == "3":
        code = đọc "Mã suất: "
        qty_text = đọc "Số vé: "
        try:
            remaining = book(shows, code, qty_text)
            in "Đặt vé thành công. Còn <k> ghế"
        ngoại lệ ValueError:
            in "Lỗi: <thông báo>"
    nếu choice == "4":
        in "Tạm biệt!"
        thoát vòng lặp
    khác:
        in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Hàm so sánh cho hai cách xếp

Hàm `_before(a, b, mode)` xác định thứ tự giữa suất `a` và suất `b`:
- **Mode `"gio"` (Giờ chiếu tăng dần, cùng giờ thì mã tăng dần):**
  - Nếu `a.gio != b.gio`: `a.gio < b.gio` (giờ sớm hơn đứng trước).
  - Ngược lại (`a.gio == b.gio`): `a.mã < b.mã` (mã từ A-Z đứng trước).
- **Mode `"ghe"` (Số ghế trống giảm dần, cùng ghế trống thì mã tăng dần):**
  - Nếu `a.ghe != b.ghe`: `a.ghe > b.ghe` (nhiều ghế hơn đứng trước).
  - Ngược lại (`a.ghe == b.ghe`): `a.mã < b.mã` (mã từ A-Z đứng trước).

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật (với cờ dừng sớm)
```
rows = bản chép sâu của shows
n = độ dài rows
passes = 0
lặp i từ 0 đến n-1:
    swapped = False
    passes += 1
    lặp j từ 0 đến n - i - 2:
        nếu không _before(rows[j], rows[j+1], mode):
            hoán đổi rows[j] và rows[j+1]
            swapped = True
    nếu chưa đổi chỗ nào (swapped == False):
        dừng (break)
trả về (rows, passes)
```

### Chạy tay xếp theo giờ trên 5 suất mẫu ban đầu

`make_shows()` ban đầu:
`[["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5], ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]`

- **Lượt 1 (passes = 1, i = 0):**
  - So S1 (19:30) và S2 (09:15): 19:30 > 09:15 → đổi chỗ. List: [S2, S1, S3, S4, S5]. `swapped = True`
  - So S1 (19:30) và S3 (14:00): 19:30 > 14:00 → đổi chỗ. List: [S2, S3, S1, S4, S5]. `swapped = True`
  - So S1 (19:30) và S4 (10:45): 19:30 > 10:45 → đổi chỗ. List: [S2, S3, S4, S1, S5]. `swapped = True`
  - So S1 (19:30) và S5 (21:50): 19:30 < 21:50 → giữ nguyên. List: [S2, S3, S4, S1, S5].
- **Lượt 2 (passes = 2, i = 1):**
  - So S2 (09:15) và S3 (14:00): giữ nguyên.
  - So S3 (14:00) và S4 (10:45): 14:00 > 10:45 → đổi chỗ. List: [S2, S4, S3, S1, S5]. `swapped = True`
  - So S3 (14:00) và S1 (19:30): giữ nguyên.
- **Lượt 3 (passes = 3, i = 2):**
  - So S2 (09:15) và S4 (10:45): giữ nguyên.
  - So S4 (10:45) và S3 (14:00): giữ nguyên.
  - Không có cặp nào đổi chỗ (`swapped = False`) → **dừng sớm**.

**Vì sao lượt cuối không đổi chỗ mà vẫn phải chạy:** Vòng lặp phát hiện `swapped = False` ở cuối lượt 3 nên đã dừng ngay sau lượt 3. Nếu không có cờ dừng sớm, thuật toán sẽ chạy đủ n-1 lượt (4 lượt) dù dữ liệu đã được xếp xong từ lượt 3. Cờ dừng sớm giúp tiết kiệm các lượt dư thừa khi lịch đã có thứ tự gần như hoàn chỉnh (thường gặp ở lịch chiếu sau khi bán vé hoặc cập nhật nhỏ).
