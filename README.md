# 🚀 TikTok Shop Product Scraper

Công cụ tự động thu thập thông tin sản phẩm từ TikTok Shop và lưu trực tiếp vào Google Sheets với khả năng chống phát hiện mạnh mẽ.

## ✨ Tính năng chính

### 🎯 Tính năng cốt lõi
- ✅ **Scrape tự động**: Thu thập thông tin sản phẩm từ TikTok Shop
- ✅ **Google Sheets Integration**: Lưu dữ liệu tự động vào Google Sheets
- ✅ **Smart Update**: Chỉ cập nhật các cột còn thiếu, không ghi đè dữ liệu đã có
- ✅ **Smart Caching**: Cache tự động để tránh scrape trùng lặp trong cùng phiên

### 🛡️ Chống phát hiện (Anti-Detection)
- ✅ **Undetected ChromeDriver**: Sử dụng Chrome đặc biệt tránh bị phát hiện
- ✅ **Chrome Profile**: Tận dụng profile đã đăng nhập để bỏ qua bước đăng nhập
- ✅ **Human Behavior Simulation**: Mô phỏng hành vi người dùng thật (scroll, hover, đọc nội dung)
- ✅ **Random Delays**: Delay ngẫu nhiên giữa các thao tác
- ✅ **CDP Override**: Override Chrome DevTools Protocol

### 🖥️ Screen Overlay (Windows)
- ✅ **Chặn tương tác**: Overlay chặn mọi click/keyboard vào Chrome khi đang scrape
- ✅ **Hiển thị tiến trình**: Hiển thị tiến trình, tên sản phẩm, progress bar
- ✅ **Thông minh**: Chỉ topmost khi Chrome active, không che app khác

### 📊 Logging & Monitoring
- ✅ **Logging chi tiết**: Theo dõi từng bước scraping
- ✅ **Console output**: Hiển thị tiến trình realtime với emoji
- ✅ **Cache status**: Hiển thị 🌐 (scrape mới) hoặc 💾 (từ cache)
- ✅ **Graceful shutdown**: Nhấn Ctrl+C để dừng an toàn

## 📊 Dữ liệu thu thập

Tool thu thập **11 loại thông tin** từ mỗi sản phẩm:

| Cột | Thông tin | Mô tả | Ví dụ |
|-----|-----------|-------|-------|
| **B** | ID sản phẩm | Trích xuất từ URL | `1234567890123456789` |
| **C** | Category | Danh mục sản phẩm | `Thời trang;Áo thun;Nam` |
| **D** | Tên sản phẩm | Tên đầy đủ | `Áo thun nam cotton 100%` |
| **E** | Giá gốc | Giá trước giảm | `299.000` |
| **F** | Giảm giá | Phần trăm giảm | `50%` |
| **G** | Giá bán | Giá sau giảm | `149.500` |
| **H** | Lượt bán | Số lượng đã bán | `5.2K` |
| **I** | Rating | Điểm đánh giá | `4.8` |
| **J** | Mô tả | Mô tả chi tiết | `Chất liệu cotton 100%...` |
| **K** | Link ảnh | URLs ảnh (ngăn cách `;`) | `https://...;https://...` |
| **L** | Shop info | Tên shop;Rating;Món bán;Followers | `Shop ABC;4.9;53.1K;2.9K+` |

## 🛠️ Cài đặt

### Bước 1: Clone repository

```bash
git clone <repository-url>
cd spy-product
```

### Bước 2: Cài đặt Python packages

```bash
pip install -r requirements.txt
```

**Packages được cài đặt:**
```
selenium>=4.15.2              # Điều khiển trình duyệt
undetected-chromedriver>=3.5.5  # Chrome chống phát hiện
gspread>=5.12.0               # Thao tác Google Sheets
google-auth>=2.23.4           # Xác thực Google API
google-auth-oauthlib>=1.1.0   # OAuth2 cho Google
google-auth-httplib2>=0.1.1   # HTTP client cho Google
beautifulsoup4>=4.12.2        # Parse HTML
lxml>=6.0.0                   # XML parser
requests>=2.31.0              # HTTP requests
fake-useragent>=2.2.0         # Random user agent
websockets>=15.0.0            # WebSocket support
pywin32                       # Windows API (cho screen overlay)
```

**Lưu ý Windows:** Nếu gặp lỗi overlay, cài thêm:
```bash
pip install pywin32
```

### Bước 3: Cấu hình Google Sheets API

#### 3.1. Tạo Google Cloud Project

1. Truy cập [Google Cloud Console](https://console.cloud.google.com/)
2. Tạo project mới hoặc chọn project có sẵn
3. Trong **APIs & Services** → **Library**, enable:
   - **Google Sheets API**
   - **Google Drive API**

#### 3.2. Tạo Service Account

1. Vào **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Nhập tên service account (ví dụ: `spy-product`)
4. Click **Create and Continue**
5. Chọn role **Editor**
6. Click **Done**

#### 3.3. Tạo và tải credentials

1. Click vào service account vừa tạo
2. Chuyển sang tab **Keys**
3. Click **Add Key** → **Create new key**
4. Chọn định dạng **JSON**
5. File JSON sẽ được tải về
6. **Đổi tên file thành `credentials.json`** và copy vào thư mục gốc của project

#### 3.4. Chia sẻ Google Sheet

1. Mở file `credentials.json`
2. Copy email trong trường `client_email` (dạng: `xxx@xxx.iam.gserviceaccount.com`)
3. Mở Google Sheet của bạn
4. Click **Share** và thêm email vừa copy với quyền **Editor**

### Bước 4: Cấu hình Chrome Profile (Quan trọng!)

Để tool sử dụng Chrome profile đã đăng nhập TikTok Shop:

#### 4.1. Tìm đường dẫn Chrome User Data

**Windows:**
```
C:\Users\<TênMáy>\AppData\Local\Google\Chrome\User Data
```

**macOS:**
```
/Users/<TênMáy>/Library/Application Support/Google/Chrome
```

**Linux:**
```
/home/<TênMáy>/.config/google-chrome
```

#### 4.2. Cách tìm nhanh:

1. Mở Chrome
2. Gõ `chrome://version` vào address bar
3. Xem dòng **Profile Path**: 
   ```
   C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data\Profile 4
   ```
4. Copy phần trước `\Profile X` hoặc `\Default`:
   ```
   C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data
   ```
5. Ghi nhớ tên profile: `Profile 4` (hoặc `Default`)

#### 4.3. Lưu ý quan trọng:

⚠️ **BẮT BUỘC:**
- Đóng **TẤT CẢ** cửa sổ Chrome trước khi chạy tool
- Kiểm tra Task Manager, đảm bảo không có process `chrome.exe`
- Đăng nhập TikTok Shop trên Chrome profile trước

⚠️ **Nếu không đóng Chrome:**
- Tool sẽ báo lỗi `target window already closed`
- Chrome profile bị lock, không thể sử dụng

### Bước 5: Chỉnh sửa config.ini

Mở file `config.ini` và cập nhật:

```ini
[GOOGLE_SHEET]
# Tên Google Sheet trên Drive (không phải URL)
sheet_name = spy

# Tên worksheet (tab) trong sheet
worksheet_name = Trang tính1

# File credentials JSON
credentials_file = credentials.json

# URL sheet (optional, để tham khảo)
sheet_url = https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit

[SCRAPER]
# Thời gian chờ trang load (giây)
page_load_timeout = 30

# Delay giữa các request (giây) - khuyến nghị: 3-5
delay_between_requests = 3

# Headless mode (True/False)
# False: Hiển thị Chrome (dễ debug)
# True: Chạy Chrome ẩn (nhanh hơn)
headless = False

# ===== QUAN TRỌNG: Sử dụng Chrome profile =====
# True: Dùng profile đã đăng nhập (khuyến nghị)
# False: Chrome mới, cần đăng nhập thủ công
use_chrome_profile = True

# Đường dẫn Chrome User Data (bỏ phần \Profile X ở cuối)
chrome_user_data_dir = C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data

# Tên profile (Default, Profile 1, Profile 2, Profile 4...)
chrome_profile_directory = Profile 4

[LOGGING]
# Mức độ log (DEBUG, INFO, WARNING, ERROR)
log_level = INFO

# File log
log_file = logs/spy_product.log
```

## 🎯 Hướng dẫn sử dụng

### 1. Chuẩn bị Google Sheet

Tạo Google Sheet với cấu trúc như sau (dòng 1 là header):

| Cột | Tiêu đề | Loại dữ liệu | Ghi chú |
|-----|---------|--------------|---------|
| **A** | Link | URL | Paste link TikTok Shop vào đây |
| **B** | Id | Text | Tự động điền |
| **C** | Category | Text | Tự động điền |
| **D** | Name | Text | Tự động điền |
| **E** | Giá gốc | Number | Tự động điền |
| **F** | Giảm giá | Text | Tự động điền |
| **G** | Giá bán | Number | Tự động điền |
| **H** | Lượt bán | Text | Tự động điền |
| **I** | Rating | Number | Tự động điền |
| **J** | Mô tả | Text | Tự động điền |
| **K** | Link ảnh | Text | Tự động điền (ngăn cách `;`) |
| **L** | Shop info | Text | Tự động điền (ngăn cách `;`) |

**Ví dụ header (dòng 1):**
```
Link | Id | Category | Name | Giá gốc | Giảm giá | Giá bán | Lượt bán | Rating | Mô tả | Link ảnh | Shop info
```

### 2. Thêm links vào Sheet

Paste các link TikTok Shop vào **cột A** (từ dòng 2 trở đi):

```
https://www.tiktok.com/shop/vn/pdp/product-name/1234567890123456789
https://www.tiktok.com/shop/vn/pdp/another-product/9876543210987654321
```

**Lưu ý:**
- Chỉ cần paste link vào cột A
- Các cột khác để trống, tool sẽ tự động điền
- Có thể paste nhiều link cùng lúc

### 3. Chạy tool

```bash
python main.py
```

### 4. Theo dõi tiến trình

Tool sẽ tự động:

1. ✅ **Kiểm tra dữ liệu**: Quét Google Sheet, tìm các dòng còn thiếu dữ liệu
2. ✅ **Hiển thị overlay**: Overlay chặn tương tác với Chrome (Windows)
3. ✅ **Mở Chrome**: Sử dụng profile đã đăng nhập
4. ✅ **Scrape từng link**: Thu thập thông tin sản phẩm
5. ✅ **Mô phỏng người dùng**: Scroll, hover, đọc nội dung (20-40s/sản phẩm)
6. ✅ **Cập nhật Sheet**: Chỉ cập nhật các cột còn thiếu
7. ✅ **Cache tự động**: Lưu cache để tránh scrape lại

**Console output mẫu:**
```
🚀 TikTok Shop Scraper
📋 Tìm thấy 10 link còn thiếu dữ liệu

[1/10] Dòng 2 - https://www.tiktok.com/shop/vn/pdp/product... ✓ 🌐 Cập nhật 11 cột
[2/10] Dòng 3 - https://www.tiktok.com/shop/vn/pdp/product... ✓ 💾 Cập nhật 5 cột
[3/10] Dòng 4 - https://www.tiktok.com/shop/vn/pdp/product... ✓ 🌐 Cập nhật 8 cột

✅ Thành công: 10 | ❌ Thất bại: 0
```

**Ký hiệu:**
- 🌐 = Scrape mới từ web
- 💾 = Lấy từ cache (nhanh hơn)
- ✓ = Thành công
- ⚠️ = Không lấy được dữ liệu
- ❌ = Lỗi

**Screen Overlay (Windows):**
- Overlay sẽ hiển thị trên Chrome window
- Hiển thị: Tiến trình, tên sản phẩm, progress bar
- Tự động ẩn khi bạn Alt+Tab sang app khác
- Tự động hiện lại khi bạn quay về Chrome

### 5. Dừng chương trình

Nhấn **Ctrl+C** để dừng an toàn:
- Tool sẽ đóng browser
- Dữ liệu đã scrape được lưu vào Google Sheet
- Có thể chạy lại để tiếp tục

## 📁 Cấu trúc project

```
spy-product/
├── main.py                          # ⭐ File chính để chạy
├── config.ini                       # ⚙️ Cấu hình
├── credentials.json                 # 🔑 Google API credentials (tạo thủ công)
├── requirements.txt                 # 📦 Python dependencies
├── README.md                        # 📖 Tài liệu này
│
├── src/                             # 📂 Source code
│   ├── core/
│   │   └── base_scraper.py         # Base class cho scraper (cache tích hợp)
│   │
│   ├── scrapers/
│   │   └── tiktok_shop_scraper.py  # TikTok Shop scraper logic
│   │
│   ├── io/
│   │   ├── google_sheet_handler.py # Google Sheets handler
│   │   ├── cache_handler.py        # Cache handler (JSON)
│   │   └── file_handler.py         # File handler (JSON/CSV)
│   │
│   ├── utils/
│   │   ├── human_behavior.py       # Mô phỏng hành vi người dùng
│   │   └── screen_overlay.py       # Overlay chặn tương tác (Windows)
│   │
│   └── logging/
│       └── logger_setup.py          # Logger configuration
│
├── logs/                            # 📝 Thư mục logs
│   └── spy_product.log             # Log file chi tiết
│
└── output/                          # 💾 Thư mục cache tạm
    └── tiktok_cache.json           # Cache file (tự động xóa sau khi chạy xong)
```

## 🔧 Xử lý sự cố

### ❌ Lỗi: "Service account does not have access"

**Nguyên nhân:** Google Sheet chưa được share với service account

**Giải pháp:**
1. Mở file `credentials.json`
2. Copy email trong trường `client_email`
3. Mở Google Sheet
4. Click **Share** → Paste email → Chọn **Editor** → **Send**

---

### ❌ Lỗi: Chrome không mở được / "target window already closed"

**Nguyên nhân:** Chrome profile đang được sử dụng

**Giải pháp:**
1. Đóng **TẤT CẢ** cửa sổ Chrome
2. Mở Task Manager (Ctrl+Shift+Esc)
3. Tìm và kết thúc tất cả process `chrome.exe`
4. Chạy lại tool

**Nếu vẫn lỗi:**
- Thử tắt `use_chrome_profile = False` trong `config.ini`
- Chạy tool, đăng nhập TikTok thủ công
- Sau đó bật lại `use_chrome_profile = True`

---

### ❌ Lỗi: Không scrape được dữ liệu / Trang trống

**Giải pháp:**

**1. Kiểm tra đã đăng nhập TikTok Shop chưa:**
```ini
use_chrome_profile = True  # Phải bật
```

**2. Tăng timeout:**
```ini
page_load_timeout = 60
delay_between_requests = 5
```

**3. Debug với headless = False:**
```ini
headless = False  # Xem Chrome đang làm gì
```

**4. Kiểm tra log:**
```bash
# Xem log chi tiết
cat logs/spy_product.log

# Hoặc trên Windows
type logs\spy_product.log
```

---

### ❌ Lỗi: Bị phát hiện là bot / Captcha

**Giải pháp:**

1. **BẮT BUỘC dùng Chrome profile:**
```ini
use_chrome_profile = True
```

2. **Tăng delay:**
```ini
delay_between_requests = 5  # Hoặc cao hơn (7-10)
```

3. **Chạy với headless = False:**
```ini
headless = False
```

4. **Đăng nhập TikTok Shop trên Chrome trước:**
   - Mở Chrome với profile đó
   - Đăng nhập TikTok Shop
   - Đóng Chrome
   - Chạy lại tool

5. **Giải captcha thủ công:**
   - Nếu xuất hiện captcha, giải thủ công
   - Tool sẽ tiếp tục sau khi giải xong

---

### ❌ Lỗi: "Profile directory not found"

**Nguyên nhân:** Tên profile không đúng

**Giải pháp:**

1. Vào `chrome://version` trên Chrome
2. Xem **Profile Path**: 
   ```
   C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data\Profile 4
   ```
3. Cập nhật `config.ini`:
   ```ini
   chrome_user_data_dir = C:\Users\ADMIN\AppData\Local\Google\Chrome\User Data
   chrome_profile_directory = Profile 4
   ```

**Lưu ý:**
- Tên profile có thể là: `Default`, `Profile 1`, `Profile 2`, `Profile 4`...
- Phải viết đúng chính tả, phân biệt hoa thường

---

### ❌ Lỗi: Overlay không hiển thị (Windows)

**Nguyên nhân:** Thiếu thư viện `pywin32`

**Giải pháp:**
```bash
pip install pywin32
```

**Nếu vẫn không hiển thị:**
- Overlay chỉ hoạt động trên Windows
- Trên macOS/Linux, overlay sẽ bị tắt tự động
- Tool vẫn chạy bình thường, chỉ không có overlay

---

### ❌ Lỗi: "No module named 'src'"

**Nguyên nhân:** Chạy file từ thư mục con

**Giải pháp:**
```bash
# Phải chạy từ thư mục gốc
cd spy-product
python main.py

# KHÔNG chạy từ thư mục con
cd spy-product/src  # ❌ SAI
python ../main.py   # ❌ SAI
```

---

### ❌ Lỗi: Cache không hoạt động

**Nguyên nhân:** File cache bị lỗi hoặc không có quyền ghi

**Giải pháp:**
```bash
# Xóa cache thủ công
rm output/tiktok_cache.json

# Hoặc trên Windows
del output\tiktok_cache.json

# Chạy lại tool
python main.py
```

## 🛡️ Tính năng Anti-Detection

Tool sử dụng nhiều kỹ thuật để tránh bị phát hiện là bot:

### 1. Undetected ChromeDriver
- Sử dụng `undetected-chromedriver` thay vì Selenium thông thường
- Tự động patch Chrome để ẩn các dấu hiệu automation
- Hỗ trợ auto-detect Chrome version

### 2. Chrome Profile
- Sử dụng profile thật đã đăng nhập
- Giữ nguyên cookies, localStorage, session
- Không cần đăng nhập lại mỗi lần chạy

### 3. Human Behavior Simulation
Tool mô phỏng hành vi người dùng thật qua 4 giai đoạn:

**Giai đoạn 1: Vừa vào trang (3-5s)**
- Đợi trang tải
- Accept cookies banner
- Nhìn tổng quan
- Di chuyển chuột ngẫu nhiên

**Giai đoạn 2: Khám phá (5-10s)**
- Scroll xem nội dung
- Hover qua các phần tử
- Click vào khoảng trống (30% xác suất)

**Giai đoạn 3: Đọc nội dung (10-25s)**
- Đọc tiêu đề (1-3s)
- Xem hình ảnh (2-5s)
- Đọc mô tả từng đoạn (3-5 đoạn, mỗi đoạn 2-5s)
- Scroll lên xuống ngẫu nhiên
- Hover text (60% xác suất)

**Giai đoạn 4: Hoàn tất (2-3s)**
- Scroll lên đầu trang
- Di chuột cuối cùng
- Pause trước khi scrape

**Tổng thời gian: 20-40s/sản phẩm**

### 4. Random Delays
- Delay giữa các request: 3-5s (có thể tùy chỉnh)
- Delay giữa các thao tác: 0.3-2s
- Scroll smooth: 20 bước, mỗi bước 0.05s

### 5. CDP Override
- Override Chrome DevTools Protocol
- Ẩn thuộc tính `navigator.webdriver`
- Ẩn thuộc tính automation

### 6. Random User-Agent
- Thay đổi user agent mỗi lần chạy
- Sử dụng user agent thật từ Chrome/Edge

## 🖥️ Screen Overlay - Chặn tương tác (Windows)

Tính năng độc đáo giúp tránh làm gián đoạn quá trình scraping:

### Cách hoạt động:

**1. Khi Chrome đang scrape:**
- Overlay hiển thị phủ lên Chrome window
- Chặn hoàn toàn mọi click/keyboard
- Hiển thị thông tin: Tiến trình, tên sản phẩm, progress bar

**2. Khi bạn chuyển sang app khác (Alt+Tab):**
- Overlay tự động tắt topmost
- Không che app khác
- Chrome vẫn tiếp tục scrape ở background

**3. Khi bạn quay lại Chrome:**
- Overlay tự động bật topmost lại
- Tiếp tục chặn tương tác

### Hiển thị thông tin:

```
┌─────────────────────────────────────────┐
│  🤖 Đang scraping... Vui lòng không     │
│      thao tác!                          │
│                                         │
│  📍 [3/10] Áo thun nam cotton 100%...   │
│                                         │
│  ████████████░░░░░░░░░░░░░░░░ 30%      │
│                                         │
│  💡 Bạn có thể Alt+Tab sang app khác    │
└─────────────────────────────────────────┘
```

### Tắt overlay:

Nếu không muốn dùng overlay, comment dòng này trong `main.py`:

```python
# from src.utils.screen_overlay import get_overlay
```

Hoặc tắt trong code `tiktok_shop_scraper.py`:

```python
# overlay.show(driver=self.driver)  # Comment dòng này
```

## 📊 Cache System

Tool sử dụng cache tạm thời trong quá trình chạy:

### Cách hoạt động:

1. **Khi scrape link mới:**
   - Scrape từ web
   - Lưu vào cache file `output/tiktok_cache.json`
   - Hiển thị 🌐 trên console

2. **Khi gặp link đã scrape:**
   - Lấy từ cache (nhanh hơn)
   - Không cần mở Chrome
   - Hiển thị 💾 trên console

3. **Khi hoàn thành hoặc gặp lỗi:**
   - Cache tự động xóa
   - Lần chạy tiếp theo sẽ tạo cache mới

### Cấu trúc cache:

```json
{
  "abc123...": {
    "url": "https://www.tiktok.com/shop/vn/pdp/product/123...",
    "product_data": {
      "id": "123...",
      "name": "Áo thun nam...",
      "price": "149.500",
      ...
    },
    "cached_at": "2025-11-02 14:30:15"
  }
}
```

### Xóa cache thủ công:

```bash
# Xóa cache
rm output/tiktok_cache.json

# Hoặc trên Windows
del output\tiktok_cache.json
```

## 🎯 Tính năng Smart Update

Tool chỉ cập nhật các cột còn thiếu dữ liệu, không ghi đè dữ liệu đã có.

### Ví dụ:

**Trước khi chạy:**
| Link | Id | Name | Giá bán | Lượt bán | Rating | Mô tả |
|------|----|----- |---------|----------|--------|-------|
| https://... | | | | | | |
| https://... | 123 | Áo thun | 149.500 | | | |
| https://... | 456 | Quần jean | | | 4.8 | Chất jean... |

**Sau khi chạy:**
| Link | Id | Name | Giá bán | Lượt bán | Rating | Mô tả |
|------|----|----- |---------|----------|--------|-------|
| https://... | 789 | Áo khoác | 299.000 | 5.2K | 4.9 | Chất... |
| https://... | 123 | Áo thun | 149.500 | 3.1K | 4.7 | Cotton... |
| https://... | 456 | Quần jean | 399.000 | 8.5K | 4.8 | Chất jean... |

**Lưu ý:**
- Dòng 2: Giữ nguyên `Id`, `Name`, `Giá bán` đã có, chỉ thêm `Lượt bán`, `Rating`, `Mô tả`
- Dòng 3: Giữ nguyên `Id`, `Rating`, `Mô tả` đã có, chỉ thêm `Name`, `Giá bán`, `Lượt bán`

### Lợi ích:

✅ **Không ghi đè dữ liệu đã có** - An toàn khi chạy lại  
✅ **Tiết kiệm thời gian** - Chỉ scrape cột thiếu  
✅ **Linh hoạt** - Có thể chạy nhiều lần để bổ sung dữ liệu  
✅ **Kiểm soát** - Bạn có thể sửa thủ công một số cột, tool sẽ không ghi đè  

## 📄 Log Files

Tool ghi log chi tiết vào file để debug:

### Vị trí log:
```
logs/spy_product.log
```

### Mức độ log:

Cấu hình trong `config.ini`:

```ini
[LOGGING]
log_level = INFO  # DEBUG, INFO, WARNING, ERROR
```

- **DEBUG**: Chi tiết nhất (mọi thao tác)
- **INFO**: Thông tin chung (khuyến nghị)
- **WARNING**: Chỉ cảnh báo
- **ERROR**: Chỉ lỗi

### Xem log:

```bash
# Xem toàn bộ log
cat logs/spy_product.log

# Xem log realtime (Linux/macOS)
tail -f logs/spy_product.log

# Xem log trên Windows
type logs\spy_product.log

# Xem 50 dòng cuối
tail -n 50 logs/spy_product.log
```

### Ví dụ log:

```
2025-11-02 14:30:15 - INFO - Bắt đầu TikTok Shop Scraper
2025-11-02 14:30:16 - INFO - Đã kết nối thành công đến Google Sheet: spy
2025-11-02 14:30:17 - INFO - Tìm thấy 10 links thiếu dữ liệu
2025-11-02 14:30:18 - INFO - ✅ Đã khởi tạo TikTok Scraper - Direct Mode
2025-11-02 14:30:20 - INFO - [1/10] Xử lý dòng 2: https://www.tiktok.com/...
2025-11-02 14:30:22 - INFO - 🔍 Bắt đầu scrape: https://www.tiktok.com/...
2025-11-02 14:30:25 - INFO - 🤖 BẮT ĐẦU MÔ PHỎNG HÀNH VI NGƯỜI DÙNG
2025-11-02 14:30:50 - INFO - ✅ HOÀN THÀNH - SẴN SÀNG SCRAPE
2025-11-02 14:30:52 - INFO - ✓ Tên: Áo thun nam cotton 100%
2025-11-02 14:30:53 - INFO - ✓ Giá bán thực tế: 149.500
2025-11-02 14:30:55 - INFO - ✅ Scrape thành công: Áo thun nam cotton 100%
2025-11-02 14:30:56 - INFO - Cập nhật 11 cột thiếu vào dòng 2
```

## 📝 Lưu ý quan trọng

### ⚠️ Bắt buộc:

- **Đóng Chrome**: Phải đóng tất cả cửa sổ Chrome trước khi chạy
- **Đăng nhập TikTok**: Đăng nhập TikTok Shop trên Chrome profile trước
- **Delay hợp lý**: Đặt `delay_between_requests` >= 3 giây
- **Share Google Sheet**: Phải share sheet với service account email

### ⚠️ Khuyến nghị:

- **Không spam**: Không scrape quá nhiều sản phẩm trong thời gian ngắn
- **Tuân thủ ToS**: Chỉ scrape cho mục đích cá nhân, nghiên cứu
- **Backup dữ liệu**: Tải Google Sheet về định kỳ để backup
- **Kiểm tra log**: Xem log khi gặp lỗi để debug

### ✅ An toàn:

- **Credentials**: Không commit file `credentials.json` lên Git
- **Cache tự động xóa**: File cache sẽ tự động xóa sau khi hoàn thành
- **Graceful shutdown**: Nhấn Ctrl+C để dừng an toàn
- **Overlay thông minh**: Tự động ẩn/hiện khi chuyển tab

## 🚀 Tips & Tricks

### 1. Scrape hiệu quả hơn

**Tăng tốc độ (rủi ro cao hơn):**
```ini
delay_between_requests = 2
headless = True
```

**An toàn hơn (chậm hơn):**
```ini
delay_between_requests = 5
headless = False
```

### 2. Debug khi gặp lỗi

**Bật debug mode:**
```ini
log_level = DEBUG
headless = False
```

**Xem Chrome đang làm gì:**
- Đặt `headless = False`
- Quan sát Chrome window
- Xem log chi tiết

### 3. Chạy nhiều lần

Tool hỗ trợ chạy lại bao nhiêu lần cũng được:

- ✅ Tự động bỏ qua dòng đã có đủ dữ liệu
- ✅ Chỉ cập nhật cột còn thiếu
- ✅ Không ghi đè dữ liệu đã có
- ✅ Cache tự động xóa sau mỗi lần chạy

### 4. Xử lý khi bị gián đoạn

**Nếu tool bị dừng giữa chừng:**
- Dữ liệu đã scrape được lưu vào Google Sheet
- Chạy lại để tiếp tục từ dòng còn thiếu
- Cache sẽ được tạo lại

**Dừng an toàn:**
- Nhấn **Ctrl+C**
- Tool sẽ đóng browser
- Dữ liệu được lưu

### 5. Tối ưu Google Sheets

**Giảm lag khi sheet lớn:**
- Tách thành nhiều sheet nhỏ (mỗi sheet 100-200 dòng)
- Hoặc dùng nhiều worksheet (tab)

**Cấu trúc đề xuất:**
```
Sheet 1: Trang tính1 (dòng 1-100)
Sheet 2: Trang tính2 (dòng 101-200)
Sheet 3: Trang tính3 (dòng 201-300)
```

### 6. Chạy trên VPS/Server

**Nếu chạy trên VPS không có GUI:**
```ini
headless = True
use_chrome_profile = False  # VPS thường không có Chrome profile
```

**Cài Chrome trên VPS:**
```bash
# Ubuntu/Debian
wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
sudo sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
sudo apt update
sudo apt install google-chrome-stable

# CentOS/RHEL
sudo yum install google-chrome-stable
```

## 🤝 Hỗ trợ

Nếu gặp vấn đề:

1. ✅ **Kiểm tra file log**: `logs/spy_product.log`
2. ✅ **Xem console output** khi chạy
3. ✅ **Kiểm tra Google Sheet** đã share với service account
4. ✅ **Đảm bảo Chrome profile** đúng và đã đăng nhập
5. ✅ **Đóng tất cả cửa sổ Chrome** trước khi chạy
6. ✅ **Kiểm tra kết nối internet**
7. ✅ **Xem phần "Xử lý sự cố"** ở trên

## 🔒 Bảo mật

### ⚠️ KHÔNG làm:

- ❌ **KHÔNG** commit `credentials.json` lên Git
- ❌ **KHÔNG** chia sẻ file credentials với người khác
- ❌ **KHÔNG** public Google Sheet có dữ liệu nhạy cảm
- ❌ **KHÔNG** để credentials trong code

### ✅ Nên làm:

- ✅ Thêm vào `.gitignore`:
```gitignore
credentials.json
*.log
output/
__pycache__/
*.pyc
.env
```

- ✅ Sử dụng biến môi trường cho thông tin nhạy cảm
- ✅ Định kỳ rotate credentials
- ✅ Chỉ cấp quyền Editor cho service account (không phải Owner)

## 🔄 Cập nhật

Để cập nhật tool lên phiên bản mới:

```bash
# Pull code mới
git pull origin main

# Cập nhật dependencies
pip install -r requirements.txt --upgrade

# Kiểm tra config.ini có thay đổi không
# So sánh với config.ini.example nếu có
```

## 📜 License

MIT License - Tự do sử dụng cho mục đích cá nhân và thương mại.

---

## 🎉 Changelog

### v2.0 (Current) - 2025-11-02

**Tính năng mới:**
- ✅ Screen Overlay chặn tương tác (Windows)
- ✅ Overlay tự động ẩn/hiện khi chuyển tab
- ✅ Smart Update - Chỉ cập nhật cột còn thiếu
- ✅ Cache system tự động
- ✅ Hiển thị emoji 🌐/💾 cho cache status
- ✅ Graceful shutdown (Ctrl+C)
- ✅ Tối ưu console output
- ✅ Human behavior simulation (20-40s/sản phẩm)
- ✅ Thu thập thêm: Category, Giá gốc, Giảm giá, Shop info

**Cải tiến:**
- ✅ Tối ưu scraping logic
- ✅ Xử lý lỗi tốt hơn
- ✅ Logging chi tiết hơn
- ✅ Code structure rõ ràng hơn

### v1.0 - 2025-10-01

**Tính năng cơ bản:**
- ✅ Scrape cơ bản từ TikTok Shop
- ✅ Google Sheets integration
- ✅ Chrome profile support
- ✅ Anti-detection features
- ✅ Basic caching

---

**✨ Chúc bạn scrape thành công! 🎉**

*Developed with ❤️ for TikTok Shop sellers*

---

## 📞 Liên hệ

Nếu có câu hỏi hoặc góp ý, vui lòng tạo issue trên GitHub.

