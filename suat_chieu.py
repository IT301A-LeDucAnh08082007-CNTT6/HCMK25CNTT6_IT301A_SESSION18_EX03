"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    text = text.strip()
    parts = text.split(":")
    if len(parts) != 2 or len(parts[0]) != 2 or len(parts[1]) != 2:
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hh, mm = parts
    if not (hh.isdigit() and mm.isdigit()):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hour = int(hh)
    minute = int(mm)
    if hour < 8 or hour > 23:
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    if hour == 23 and minute > 59:
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    if minute < 0 or minute > 59:
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    return text


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    key = code.strip().upper()
    for show in shows:
        if show[0].strip().upper() == key:
            return show
    raise ValueError("Không có suất %s" % code.strip().upper())


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    code = code.strip().upper()
    if not code:
        raise ValueError("Mã suất trống hoặc đã có: %s" % code)
    for show in shows:
        if show[0].strip().upper() == code:
            raise ValueError("Mã suất trống hoặc đã có: %s" % code)
    film = film.strip()
    if not film:
        raise ValueError("Tên phim không được để trống")
    time_str = check_time(time_text)
    seats_text = seats_text.strip()
    try:
        seats = int(seats_text)
    except ValueError:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    if seats < 0 or seats > 200:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    shows.append([code, film, time_str, seats])
    return code


def _before(a, b, mode):
    """Trả True nếu suất a đứng trước suất b theo cách xếp mode ("gio" hoặc "ghe")."""
    if mode == "gio":
        if a[2] != b[2]:
            return a[2] < b[2]
        return a[0] < b[0]
    else:  # mode == "ghe"
        if a[3] != b[3]:
            return a[3] > b[3]  # ghế trống giảm dần
        return a[0] < b[0]


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    rows = [show[:] for show in shows]  # bản chép, không sửa lịch gốc
    n = len(rows)
    passes = 0
    if n <= 1:
        return rows, 0
    for i in range(n):
        swapped = False
        passes += 1
        for j in range(0, n - i - 1):
            if not _before(rows[j], rows[j + 1], mode):
                rows[j], rows[j + 1] = rows[j + 1], rows[j]
                swapped = True
        if not swapped:
            break
    return rows, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    qty_text = qty_text.strip()
    try:
        qty = int(qty_text)
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 10")
    if qty < 1 or qty > 10:
        raise ValueError("Số vé phải từ 1 đến 10")
    if show[3] < qty:
        raise ValueError("Suất %s chỉ còn %d ghế" % (show[0].strip().upper(), show[3]))
    show[3] -= qty
    return show[3]
