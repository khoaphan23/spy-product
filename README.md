# 🚀 TikTok Shop Product Scraper

Công cụ tự động thu thập thông tin sản phẩm từ TikTok Shop và lưu trực tiếp vào Google Sheets.

## ✨ Tính năng chính

- ✅ **Scrape tự động**: Thu thập thông tin sản phẩm từ TikTok Shop
- ✅ **Google Sheets Integration**: Lưu dữ liệu tự động vào Google Sheets
- ✅ **Anti-Detection**: Sử dụng undetected-chromedriver để tránh bị phát hiện
- ✅ **Chrome Profile**: Tận dụng profile đã đăng nhập để bỏ qua bước đăng nhập
- ✅ **Smart Caching**: Cache tạm thời để tránh scrape trùng lặp
- ✅ **Human-like Behavior**: Random delays và scroll như người dùng thật
- ✅ **Logging chi tiết**: Theo dõi quá trình xử lý

## 📊 Dữ liệu thu thập

| Thông tin | Mô tả |
|-----------|-------|
| **ID sản phẩm** | Trích xuất từ URL |
| **Tên sản phẩm** | Tên đầy đủ của sản phẩm |
| **Giá bán** | Giá hiện tại |
| **Lượt bán** | Số lượng đã bán |
| **Đánh giá** | Rating (1-5 sao) |
| **Số lượng đánh giá** | Tổng số đánh giá |
| **Mô tả** | Mô tả chi tiết sản phẩm |
| **Hình ảnh** | URLs tất cả ảnh sản phẩm |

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

### Bước 3: Cấu hình Google Sheets API

#### 3.1. Tạo Google Cloud Project

1. Truy cập [Google Cloud Console](https://console.cloud.google.com/)
2. Tạo project mới hoặc chọn project có sẵn
3. Trong **APIs & Services**, enable:
   - Google Sheets API
   - Google Drive API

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
2. Copy email trong trường `client_email`
3. Mở Google Sheet của bạn
4. Click **Share** và thêm email vừa copy với quyền **Editor**

### Bước 4: Cấu hình Chrome Profile

Để tool sử dụng Chrome profile đã đăng nhập TikTok Shop:

#### Windows:
```
C:\Users\<TênMáy>\AppData\Local\Google\Chrome\User Data
```

#### macOS:
```
/Users/<TênMáy>/Library/Application Support/Google/Chrome
```

#### Linux:
```
/home/<TênMáy>/.config/google-chrome
```

**Cách tìm nhanh:**
1. Mở Chrome
2. Gõ `chrome://version` vào address bar
3. Copy đường dẫn **Profile Path**, bỏ phần `\Default` ở cuối

**⚠️ Lưu ý quan trọng:**
- Đóng **TẤT CẢ** cửa sổ Chrome trước khi chạy tool
- Đăng nhập TikTok Shop trên Chrome profile trước

### Bước 5: Chỉnh sửa config.ini

Mở file `config.ini` và cập nhật:

```ini
[GOOGLE_SHEET]
sheet_name = spy                    # Tên Google Sheet trên Drive
worksheet_name = Trang tính1        # Tên tab trong sheet
credentials_file = credentials.json

[SCRAPER]
page_load_timeout = 30
delay_between_requests = 3
headless = False                    # False để xem Chrome, True để chạy ngầm
use_chrome_profile = True           # QUAN TRỌNG: True để dùng profile đã login
chrome_user_data_dir = <Đường dẫn Chrome User Data của bạn>
chrome_profile_directory = Default  # Hoặc Profile 1, Profile 2...

[LOGGING]
log_level = INFO
log_file = logs/spy_product.log
```

## 🎯 Hướng dẫn sử dụng

### 1. Chuẩn bị Google Sheet

Tạo Google Sheet với cấu trúc như sau:

| Cột | Tiêu đề | Mô tả |
|-----|---------|-------|
| A | Link | Link sản phẩm TikTok Shop |
| B | Id | ID sản phẩm (tự động) |
| C | Name | Tên sản phẩm (tự động) |
| D | Giá bán | Giá (tự động) |
| E | Lượt bán | Số lượng đã bán (tự động) |
| F | Sao sản phẩm | Rating (tự động) |
| G | Đánh giá | Số đánh giá (tự động) |
| H | Mô tả | Mô tả chi tiết (tự động) |
| I | Link ảnh | URLs ảnh, mỗi ảnh 1 dòng (tự động) |

### 2. Thêm links vào Sheet

Paste các link TikTok Shop vào **cột A** (từ dòng 2 trở đi):

```
https://www.tiktok.com/shop/vn/pdp/product-name/1234567890123456789
```

### 3. Chạy tool

```bash
python main.py
```

### 4. Theo dõi tiến trình

Tool sẽ tự động:
- ✅ Mở Chrome với profile đã đăng nhập
- ✅ Lần lượt truy cập các link
- ✅ Thu thập thông tin sản phẩm
- ✅ Cập nhật vào Google Sheet
- ✅ Đánh dấu ✓ ở cột I cho dòng đã xử lý

**Console output:**
```
🚀 TikTok Shop Scraper
📋 Tìm thấy 10 link

[1/10] https://www.tiktok.com/shop/vn/pdp/product...
    ✓ Tên sản phẩm ABC...
[2/10] https://www.tiktok.com/shop/vn/pdp/product...
    ✓ Tên sản phẩm XYZ...

✅ Thành công: 10 | ❌ Thất bại: 0
```

## 📁 Cấu trúc project

```
spy-product/
├── main.py                          # File chính để chạy
├── config.ini                       # Cấu hình
├── credentials.json                 # Google API credentials (tạo thủ công)
├── requirements.txt                 # Python dependencies
├── README.md                        # Tài liệu này
│
├── src/
│   ├── core/
│   │   └── base_scraper.py         # Base class cho scraper
│   │
│   ├── scrapers/
│   │   └── tiktok_shop_scraper.py  # TikTok Shop scraper logic
│   │
│   ├── io/
│   │   ├── google_sheet_handler.py # Google Sheets handler
│   │   ├── cache_handler.py        # Cache handler
│   │   └── file_handler.py         # JSON/CSV handler
│   │
│   └── logging/
│       └── logger_setup.py          # Logger configuration
│
├── logs/                            # Thư mục logs
│   └── spy_product.log             # Log file chi tiết
```

## 🔧 Xử lý sự cố

### ❌ Lỗi: "Service account does not have access"

**Nguyên nhân:** Google Sheet chưa được share với service account

**Giải pháp:**
1. Mở file `credentials.json`
2. Copy email trong `client_email`
3. Share Google Sheet với email đó (quyền Editor)

---

### ❌ Lỗi: Chrome không mở được

**Nguyên nhân:** Chrome profile đang được sử dụng

**Giải pháp:**
1. Đóng **TẤT CẢ** cửa sổ Chrome
2. Kiểm tra Task Manager, đảm bảo không có process `chrome.exe`
3. Chạy lại tool

---

### ❌ Lỗi: Không scrape được dữ liệu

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

---

### ❌ Lỗi: Bị phát hiện là bot

**Giải pháp:**

1. **BẮT BUỘC dùng Chrome profile:**
```ini
use_chrome_profile = True
```

2. **Tăng delay:**
```ini
delay_between_requests = 5  # Hoặc cao hơn
```

3. **Chạy với headless = False:**
```ini
headless = False
```

4. **Đăng nhập TikTok Shop trên Chrome trước**

---

### ❌ Lỗi: "Profile directory not found"

**Giải pháp:**

Kiểm tra tên profile chính xác:
1. Vào `chrome://version`
2. Xem **Profile Path**: `...\User Data\Profile 4`
3. Cập nhật config:
```ini
chrome_profile_directory = Profile 4
```

## 🛡️ Tính năng Anti-Detection

Tool sử dụng nhiều kỹ thuật để tránh bị phát hiện:

- ✅ **Undetected ChromeDriver**: Phiên bản Chrome đặc biệt
- ✅ **Chrome Profile**: Sử dụng profile thật đã đăng nhập
- ✅ **Random User-Agent**: Thay đổi user agent
- ✅ **Random Delays**: Delay ngẫu nhiên giữa các thao tác
- ✅ **Human Scrolling**: Scroll như người dùng thật
- ✅ **Anti-Automation Flags**: Ẩn các thuộc tính automation
- ✅ **CDP Override**: Override Chrome DevTools Protocol

## 📝 Lưu ý quan trọng

- ⚠️ **Không spam**: Đặt `delay_between_requests` >= 3 giây
- ⚠️ **Tuân thủ ToS**: Chỉ scrape cho mục đích cá nhân, nghiên cứu
- ⚠️ **Đóng Chrome**: Phải đóng tất cả cửa sổ Chrome trước khi chạy
- ⚠️ **Cache tự động xóa**: File cache sẽ tự động xóa sau khi hoàn thành
- ✅ **An toàn credentials**: Không commit file `credentials.json` lên Git

## 📊 Cache System

Tool sử dụng cache tạm thời trong quá trình chạy:

- **Cache file**: `output/tiktok_cache.json`
- **Tự động tạo**: Khi bắt đầu scrape
- **Tự động xóa**: Khi hoàn thành hoặc gặp lỗi
- **Mục đích**: Tránh scrape lại link trùng lặp trong cùng một lần chạy

## 📄 Log Files

Theo dõi chi tiết quá trình xử lý tại:

```
logs/spy_product.log
```

Mức độ log được cấu hình trong `config.ini`:
- `DEBUG`: Chi tiết nhất (để debug)
- `INFO`: Thông tin chung (khuyến nghị)
- `WARNING`: Chỉ cảnh báo
- `ERROR`: Chỉ lỗi

## 🤝 Hỗ trợ

Nếu gặp vấn đề:

1. ✅ Kiểm tra file log: `logs/spy_product.log`
2. ✅ Xem console output khi chạy
3. ✅ Kiểm tra Google Sheet đã share với service account
4. ✅ Đảm bảo Chrome profile đúng và đã đăng nhập

## 🔒 Bảo mật

- ⚠️ **KHÔNG** commit `credentials.json` lên Git
- ⚠️ **KHÔNG** chia sẻ file credentials với người khác
- ✅ Thêm vào `.gitignore`:
```
credentials.json
*.log
output/
```

## 📜 License

MIT License

---

**✨ Chúc bạn scrape thành công! 🎉**

*Developed with ❤️ for TikTok Shop sellers*