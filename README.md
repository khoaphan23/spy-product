# 🚀 Multi-Platform Product Scraper

Công cụ tự động thu thập thông tin sản phẩm từ **TikTok Shop** và **Etsy**, lưu trực tiếp vào Google Sheets.

## ✨ Tính năng chính

- ✅ **Multi-Platform**: Hỗ trợ TikTok Shop và Etsy
- ✅ **Google Sheets Integration**: Lưu dữ liệu tự động
- ✅ **Smart Update**: Chỉ cập nhật cột thiếu, không ghi đè dữ liệu có sẵn
- ✅ **Dynamic Selector System**: Dễ cập nhật khi sàn thay đổi
- ✅ **Anti-Detection**: Chrome profile + Human behavior + Random timing
- ✅ **Smart Caching**: Tránh scrape trùng lặp

## 📊 Dữ liệu thu thập

**11 loại thông tin:** ID, Category, Name, Giá gốc, Giảm giá, Giá bán, Lượt bán, Rating, Mô tả, Link ảnh, Shop info

## 🛠️ Cài đặt nhanh

### 1. Clone & Install

```bash
git clone <repository-url>
cd spy-product
pip install -r requirements.txt
```

### 2. Cấu hình Google Sheets API

1. Tạo project tại [Google Cloud Console](https://console.cloud.google.com/)
2. Enable **Google Sheets API** và **Google Drive API**
3. Tạo **Service Account** → Download **credentials.json** → Đặt vào thư mục gốc
4. Share Google Sheet với email trong `credentials.json` (quyền Editor)

### 3. Cấu hình Chrome Profile

1. Gõ `chrome://version` → Copy **Profile Path**:
   ```
   C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data\Profile 4
   ```
2. Lấy 2 thông tin:
   - User Data: `C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data`
   - Profile: `Profile 4` (hoặc `Default`)

3. **Đăng nhập TikTok Shop/Etsy** trên Chrome profile này

### 4. Cấu hình config.ini

```ini
[GOOGLE_SHEET]
sheet_name = spy
worksheet_name = Trang tính1
credentials_file = credentials.json

[SCRAPER]
page_load_timeout = 30
delay_between_requests = 3    # TikTok: 2-3s, Etsy: 3-5s
headless = False              # False = hiển thị Chrome
use_chrome_profile = True     # BẮT BUỘC = True

chrome_user_data_dir = C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data
chrome_profile_directory = Profile 4

[LOGGING]
log_level = INFO
log_file = logs/spy_product.log
```

## 🎯 Sử dụng

### 1. Chuẩn bị Google Sheet

**Dòng 1 (header):**
```
Link | Id | Category | Name | Giá gốc | Giảm giá | Giá bán | Lượt bán | Rating | Mô tả | Link ảnh | Shop info
```

### 2. Thêm links vào cột A

```
https://www.tiktok.com/shop/vn/pdp/product-name/1234567890
https://www.etsy.com/listing/1234567890/product-name
```

✅ Có thể **trộn lẫn** TikTok và Etsy trong cùng 1 sheet

### 3. Chạy tool

⚠️ **QUAN TRỌNG**: Đóng **TẤT CẢ** cửa sổ Chrome trước khi chạy!

```bash
python main.py
```

### 4. Kết quả

```
🚀 Multi-Platform Product Scraper
📋 Tìm thấy 15 link còn thiếu dữ liệu
  - TikTok: 8 links
  - Etsy: 7 links

[1/15] 🛍️ TikTok - Dòng 2 - https://tiktok.com/... ✓ 🌐 11 cột (18s)
[2/15] 🎨 Etsy - Dòng 3 - https://etsy.com/... ✓ 🌐 10 cột (32s)
[3/15] 🛍️ TikTok - Dòng 4 - https://tiktok.com/... ✓ 💾 5 cột (1s)

✅ Thành công: 15 | ❌ Thất bại: 0
```

**Ký hiệu:**
- 🛍️ = TikTok | 🎨 = Etsy
- 🌐 = Scrape mới | 💾 = Từ cache
- ✓ = Thành công | ❌ = Lỗi

## 🤖 Chống phát hiện Bot

### TikTok - Nhanh (15-25s/sản phẩm) ⚡

- Scroll nhanh (1-1.5s)
- Tương tác vừa phải (30-50%)
- Delay: 2-3s giữa các request

### Etsy - Cẩn trọng (25-45s/sản phẩm) 🛡️

- Scroll chậm (1.8-2.5s)
- Tương tác nhiều (70-85% hover)
- Scroll lại đọc kỹ (40%)
- Delay: 3-5s giữa các request

### Kỹ thuật chung

✅ **Scroll tự nhiên**: 25-35 bước với dao động, dừng giữa chừng  
✅ **Di chuột smooth**: 8-15 bước theo đường cong  
✅ **Hành vi ngẫu nhiên**: Hover, pause, scroll lại  

## 📁 Cấu trúc project

```
spy-product/
├── main.py                    # ⭐ Chạy tool
├── config.ini                 # ⚙️ Cấu hình
├── credentials.json           # 🔑 Google credentials
├── requirements.txt           # 📦 Dependencies
│
├── src/
│   ├── config/
│   │   └── site_data_config.py     # 🎯 Selectors cho TikTok/Etsy
│   ├── scrapers/
│   │   ├── tiktok_scraper.py       # TikTok scraper
│   │   ├── etsy_scraper.py         # Etsy scraper
│   │   └── selector_helper.py      # Dynamic selector
│   ├── io/
│   │   ├── google_sheet_handler.py
│   │   └── cache_handler.py
│   └── utils/
│       ├── human_behavior.py       # Mô phỏng người dùng
│       └── screen_overlay.py       # Overlay (Windows)
│
└── logs/
    └── spy_product.log        # Log file
```

## 🎯 Dynamic Selector System

### Khi sàn thay đổi giao diện

**Bước 1:** Mở `src/config/site_data_config.py`

**Bước 2:** Tìm field bị lỗi (ví dụ: `'name'`)

**Bước 3:** Thêm selector mới vào **đầu mảng**:

```python
'name': [
    {
        'type': SelectorType.CSS,
        'selector': 'h1.new-class',  # ← Selector mới
        'description': 'New selector (Nov 2025)'
    },
    {
        'type': SelectorType.CSS,
        'selector': 'h1.old-class',  # ← Cũ (fallback)
        'description': 'Old selector'
    }
]
```

**Bước 4:** Chạy lại → Tự động dùng selector mới!

### Cách tìm selector mới

1. Chrome DevTools (F12)
2. Click "Select element" (Ctrl+Shift+C)
3. Click vào phần tử cần lấy
4. Copy selector (CSS hoặc XPath)

## 🔧 Xử lý sự cố

### ❌ Chrome không mở được

**Giải pháp:**
1. Đóng **TẤT CẢ** cửa sổ Chrome
2. Task Manager → Tắt tất cả `chrome.exe`
3. Chạy lại tool

### ❌ Không scrape được dữ liệu

**Giải pháp:**
1. Kiểm tra đã đăng nhập TikTok/Etsy chưa
2. Đặt `headless = False` để xem Chrome
3. Tăng `page_load_timeout = 60`
4. Xem log: `logs/spy_product.log`
5. Cập nhật selector trong `site_data_config.py`

### ❌ Bị phát hiện bot / Captcha

**Giải pháp:**
1. BẮT BUỘC: `use_chrome_profile = True`
2. Tăng delay: `delay_between_requests = 5` (Etsy: 5-7s)
3. Đặt `headless = False`
4. Đăng nhập TikTok/Etsy trên Chrome trước
5. Giải captcha thủ công nếu xuất hiện

**Lưu ý Etsy:**
- Anti-bot mạnh hơn TikTok
- Nên scrape 10-20 links/lần (thay vì 50-100)
- Tăng delay lên 5-7s

### ❌ Google Sheet lỗi access

**Giải pháp:**
1. Mở `credentials.json` → Copy email `client_email`
2. Mở Google Sheet → Share với email đó (quyền Editor)

## 📊 So sánh TikTok vs Etsy

| Tiêu chí | TikTok ⚡ | Etsy 🛡️ |
|----------|-----------|---------|
| **Thời gian/sản phẩm** | 15-25s | 25-45s |
| **Delay khuyến nghị** | 2-3s | 3-5s |
| **Links/lần** | 50-100 | 10-20 |
| **Anti-bot** | Trung bình | Mạnh |
| **Khó khăn** | Dễ | Khó hơn |

## 🚀 Tips

### 1. Scrape hiệu quả

**TikTok (nhanh):**
```ini
delay_between_requests = 2
```

**Etsy (an toàn):**
```ini
delay_between_requests = 5
```

### 2. Debug

```ini
log_level = DEBUG
headless = False
```

Xem Chrome làm gì + Log chi tiết

### 3. Tối ưu Sheet lớn

- Tách nhỏ 100-200 dòng/sheet
- Hoặc tách riêng TikTok và Etsy

### 4. Cập nhật selector

**Dấu hiệu:**
- Log báo "❌ Không tìm thấy: name"
- Cột Sheet bị trống

**Khắc phục:**
1. Mở `src/config/site_data_config.py`
2. Thêm selector mới vào đầu mảng
3. Chạy lại

## 📝 Lưu ý

### ⚠️ Bắt buộc

- Đóng Chrome trước khi chạy
- Đăng nhập TikTok/Etsy trên Chrome profile
- Delay >= 2s (TikTok) hoặc >= 3-5s (Etsy)
- Share Google Sheet với service account

### ⚠️ Khuyến nghị

- **TikTok**: 50-100 links/lần
- **Etsy**: 10-20 links/lần (anti-bot mạnh)
- Tuân thủ ToS, chỉ dùng cho mục đích cá nhân
- Backup Google Sheet định kỳ

### ✅ An toàn

- Không commit `credentials.json` lên Git
- Cache tự động xóa sau khi chạy
- Nhấn Ctrl+C để dừng an toàn

## 🔒 Bảo mật

Thêm vào `.gitignore`:
```gitignore
credentials.json
*.log
output/
__pycache__/
*.pyc
```

## 🎉 Changelog

### v3.0 (Current) - 2025-11-07

**Tính năng mới:**
- ✅ Multi-Platform: TikTok + Etsy
- ✅ Adaptive Timing: Khác nhau cho từng platform
- ✅ Advanced Human Behavior: Scroll tự nhiên, di chuột smooth
- ✅ Etsy Scraper: Chuyên biệt với anti-bot mạnh

**Cải tiến:**
- ✅ Scroll mượt mà (25-35 bước, dao động, dừng giữa chừng)
- ✅ Di chuột theo đường cong (8-15 bước)
- ✅ Etsy: Nhiều tương tác hơn (85% hover, 40% scroll lại)

### v2.1 - 2025-11-03
- ✅ Dynamic Selector System
- ✅ Dễ cập nhật khi sàn thay đổi

### v2.0 - 2025-11-02
- ✅ Screen Overlay (Windows)
- ✅ Smart Update
- ✅ Cache system
- ✅ Human behavior simulation

### v1.0 - 2025-10-01
- ✅ Basic TikTok scraper
- ✅ Google Sheets integration

---

**✨ Chúc bạn scrape thành công! 🎉**

*Developed with ❤️ for E-commerce sellers*

## 📞 Liên hệ

Tạo issue trên GitHub nếu có câu hỏi.
