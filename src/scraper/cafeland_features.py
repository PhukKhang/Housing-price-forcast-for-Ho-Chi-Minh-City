import re
import unicodedata
 
# GIÁ
NEGOTIABLE_WORDS = ["thương lượng", "thỏa thuận", "thoả thuận", "liên hệ"]
 
_NUM = r"(\d+(?:[.,]\d+)?)"
TY_RE = re.compile(_NUM + r"\s*tỷ", re.I)
TRIEU_RE = re.compile(_NUM + r"\s*triệu", re.I)
PER_M2_RE = re.compile(r"/\s*m2|/\s*m²", re.I)
 
 
def _to_float(s):
    """'52.7' -> 52.7 ; '1,5' -> 1.5 (dấu phẩy là dấu thập phân tiếng Việt)."""
    return float(s.replace(",", "."))
 
 
def parse_price(price_text):
    """Chuyển chuỗi giá thành VND.
    Trả về dict: price_vnd, is_negotiable, price_is_per_m2.
    'Thương lượng' -> price_vnd = None (Không điền 0, sẽ làm lệch mô hình).
    """
    out = {"price_vnd": None, "is_negotiable": False, "price_is_per_m2": False}
    if not price_text:
        return out
 
    low = price_text.lower()
    if any(w in low for w in NEGOTIABLE_WORDS):
        out["is_negotiable"] = True
        return out
 
    out["price_is_per_m2"] = bool(PER_M2_RE.search(low))
 
    total = 0.0
    hit = False
    m = TY_RE.search(low)
    if m:
        total += _to_float(m.group(1)) * 1_000_000_000
        hit = True
    # '3 tỷ 200 triệu': phần triệu nằm sau phần tỷ, cộng dồn
    for m in TRIEU_RE.finditer(low):
        total += _to_float(m.group(1)) * 1_000_000
        hit = True
 
    out["price_vnd"] = total if hit else None
    return out
 
 
# DIỆN TÍCH
AREA_RE = re.compile(_NUM + r"\s*m\s*2?", re.I)
 
 
def parse_area(area_text):
    """'537m2' -> 537.0 ; '52.7m2' -> 52.7"""
    if not area_text:
        return None
    m = AREA_RE.search(area_text)
    return _to_float(m.group(1)) if m else None
 
 
# VỊ TRÍ
def parse_location(location):
    """'Vũng Tàu, TP. Hồ Chí Minh' -> ('Vũng Tàu', 'TP. Hồ Chí Minh')
 
    LƯU Ý: sau sáp nhập đơn vị hành chính, TP.HCM gồm cả địa bàn Bình Dương
    và Bà Rịa - Vũng Tàu cũ. Vì vậy 'Vũng Tàu, TP. Hồ Chí Minh' KHÔNG phải
    dữ liệu lỗi. Mặt bằng giá giữa các vùng này chênh rất lớn, nên 'ward'
    là đặc trưng địa lý quan trọng nhất - đừng gộp hết thành một biến.
    """
    if not location:
        return None, None
    parts = [p.strip() for p in location.split(",") if p.strip()]
    if len(parts) >= 2:
        return parts[0], parts[-1]
    return None, parts[0] if parts else None
 
 
# ĐẶC TRƯNG BÓC TỪ TIÊU ĐỀ + MÔ TẢ
BEDROOM_RE = re.compile(r"(\d{1,2})\s*(?:phòng ngủ|pn\b|p\.?n\b)", re.I)
TOILET_RE = re.compile(r"(\d{1,2})\s*(?:phòng tắm|toilet|wc\b|vs\b)", re.I)
FLOOR_RE = re.compile(r"(\d{1,2})\s*(?:tầng|lầu)", re.I)
FRONTAGE_RE = re.compile(r"(?:ngang|mặt tiền|mt)\s*:?\s*" + _NUM + r"\s*m", re.I)
 
LEGAL_PATTERNS = [
    ("sổ hồng riêng", ["sổ hồng riêng", "shr"]),
    ("sổ hồng",       ["sổ hồng", "sohong"]),
    ("sổ đỏ",         ["sổ đỏ"]),
    ("hợp đồng mua bán", ["hợp đồng mua bán", "hđmb"]),
    ("giấy tờ tay",   ["giấy tờ tay", "giấy tay"]),
]
 
TYPE_PATTERNS = [
    ("căn hộ",     ["căn hộ", "chung cư", "condotel", "officetel", "duplex", "penthouse"]),
    ("biệt thự",   ["biệt thự", "villa"]),
    ("shophouse",  ["shophouse", "shop house", "nhà phố thương mại"]),
    ("nhà mặt tiền", ["nhà mặt tiền", "mặt tiền đường", "nhà mt"]),
    ("nhà phố",    ["nhà phố", "nhà riêng", "nhà hẻm", "nhà cấp 4", "bán nhà"]),
    ("đất",        ["đất nền", "lô đất", "bán đất", "đất thổ cư", "nền đất"]),
    ("kho xưởng",  ["kho xưởng", "nhà xưởng", "nhà kho"]),
    ("khách sạn",  ["khách sạn", "nhà hàng"]),
]
 
 
def _norm(s):
    """Bỏ dấu + hạ chữ thường, để khớp cả khi tin đăng viết hoa toàn bộ."""
    s = unicodedata.normalize("NFC", s or "").lower()
    return re.sub(r"\s+", " ", s)
 
 
def _first_int(regex, text, lo=1, hi=50):
    for m in regex.finditer(text):
        try:
            v = int(m.group(1))
        except ValueError:
            continue
        if lo <= v <= hi:
            return v
    return None
 
 
def extract_text_features(title, description):
    """Bóc đặc trưng từ tiêu đề + mô tả. Trả về dict, thiếu thì None."""
    text = _norm(f"{title or ''} . {description or ''}")
 
    prop_type = None
    for name, keys in TYPE_PATTERNS:
        if any(k in text for k in keys):
            prop_type = name
            break
 
    legal = None
    for name, keys in LEGAL_PATTERNS:
        if any(k in text for k in keys):
            legal = name
            break
 
    frontage = None
    m = FRONTAGE_RE.search(text)
    if m:
        v = _to_float(m.group(1))
        if 1 <= v <= 100:
            frontage = v
 
    return {
        "property_type": prop_type,
        "bedrooms": _first_int(BEDROOM_RE, text, 1, 20),
        "toilets": _first_int(TOILET_RE, text, 1, 20),
        "floors": _first_int(FLOOR_RE, text, 1, 60),
        "frontage_m": frontage,
        "legal_status": legal,
    }
 
 
# GỘP TẤT CẢ
def build_row(raw):
    """Từ 1 dòng CSV thô -> 1 dòng đã làm sạch, sẵn sàng mô hình hóa."""
    row = dict(raw)
    row.update(parse_price(raw.get("price_text")))
    row["area_m2"] = parse_area(raw.get("area_text"))
    ward, province = parse_location(raw.get("location"))
    row["ward"] = ward
    row["province"] = province
    row.update(extract_text_features(raw.get("title"), raw.get("description")))
 
    # Giá đôi khi được rao theo m2 -> quy về tổng giá
    if row["price_is_per_m2"] and row["price_vnd"] and row["area_m2"]:
        row["price_vnd"] = row["price_vnd"] * row["area_m2"]
 
    if row["price_vnd"] and row["area_m2"]:
        row["price_per_m2"] = row["price_vnd"] / row["area_m2"]
    else:
        row["price_per_m2"] = None
    return row
 
 
CLEAN_FIELDNAMES = [
    "listing_id", "price_vnd", "area_m2", "price_per_m2",
    "ward", "province", "property_type", "bedrooms", "toilets", "floors",
    "frontage_m", "legal_status", "is_uytin", "is_vip", "is_negotiable",
    "posted_at", "title", "listing_url",
]