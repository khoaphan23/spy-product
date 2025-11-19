#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Product Scraper - Multi-platform
Scrape thông tin sản phẩm từ TikTok Shop, Etsy và các sàn TMĐT khác, lưu vào Google Sheet
"""

import configparser
import sys
import os
import warnings
import signal
import argparse
import time
from pathlib import Path
from typing import Dict, List, Any
from collections import defaultdict

# Auto-detect và set UTF-8 cho Windows
if sys.platform == 'win32':
    try:
        # Thử reconfigure stdout/stderr sang UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        # Fallback: set environment variable
        os.environ['PYTHONIOENCODING'] = 'utf-8'

# Tắt tất cả warnings và exceptions khi cleanup
warnings.filterwarnings('ignore')
os.environ['PYTHONWARNINGS'] = 'ignore'

# Thêm thư mục src vào path
sys.path.insert(0, str(Path(__file__).parent))

from src.logging.logger_setup import setup_logger
from src.io.google_sheet_handler import GoogleSheetHandler
from src.scrapers.tiktok_shop_scraper import TikTokShopScraper
from src.scrapers.etsy_scraper import EtsyScraper

def load_config(config_file='config.ini'):
    """
    Đọc cấu hình từ file config.ini
    
    Args:
        config_file: Đường dẫn file config
        
    Returns:
        dict: Dictionary chứa cấu hình
    """
    config = configparser.ConfigParser()
    config.read(config_file, encoding='utf-8')
    
    # Parse config thành dictionary
    config_dict = {
        'google_sheet': {
            'sheet_name': config.get('GOOGLE_SHEET', 'sheet_name'),
            'worksheet_name': config.get('GOOGLE_SHEET', 'worksheet_name'),
            'credentials_file': config.get('GOOGLE_SHEET', 'credentials_file'),
            'sheet_url': config.get('GOOGLE_SHEET', 'sheet_url', fallback='')
        },
        'scraper': {
            'page_load_timeout': config.getint('SCRAPER', 'page_load_timeout'),
            'delay_between_requests': config.getint('SCRAPER', 'delay_between_requests'),
            'headless': config.getboolean('SCRAPER', 'headless'),
            'use_chrome_profile': config.getboolean('SCRAPER', 'use_chrome_profile'),
            'chrome_user_data_dir': config.get('SCRAPER', 'chrome_user_data_dir', fallback=''),
            'chrome_profile_directory': config.get('SCRAPER', 'chrome_profile_directory', fallback='Default')
        },
        'logging': {
            'log_level': config.get('LOGGING', 'log_level'),
            'log_file': config.get('LOGGING', 'log_file')
        }
    }
    
    return config_dict

def detect_site_type(url: str) -> str:
    """
    Phát hiện loại site từ URL
    
    Args:
        url: URL sản phẩm
        
    Returns:
        str: 'tiktok', 'etsy', hoặc 'unknown'
    """
    # Tối ưu: Chỉ lower() một lần và cache kết quả
    url_lower = url.lower()
    
    # Tối ưu: Kiểm tra điều kiện ngắn gọn hơn
    if 'tiktok' in url_lower:
        return 'tiktok'
    elif 'etsy.com' in url_lower:
        return 'etsy'
    else:
        return 'unknown'

# Cache platform mapping để tránh tạo lại dictionary nhiều lần
_PLATFORM_MAPPING = {
    'tiktok': 'TikTok',
    'etsy': 'Etsy',
    'unknown': 'Unknown'
}

def get_platform_display_name(site_type: str) -> str:
    """
    Chuyển đổi site_type thành tên hiển thị platform
    
    Args:
        site_type: Loại site ('tiktok', 'etsy', 'unknown')
        
    Returns:
        str: Tên hiển thị platform ('TikTok', 'Etsy', 'Unknown')
    """
    return _PLATFORM_MAPPING.get(site_type, 'Unknown')

def update_missing_platforms(sheet_handler):
    """
    Cập nhật platform cho các dòng còn thiếu thông tin platform
    
    Args:
        sheet_handler: Instance GoogleSheetHandler
        
    Returns:
        int: Số dòng đã cập nhật
    """
    try:
        # Lấy tất cả dữ liệu từ sheet
        all_data = sheet_handler.worksheet.get_all_values()
        updated_count = 0
        
        # Bỏ qua header (dòng 1)
        for idx, row_data in enumerate(all_data[1:], start=2):
            # Kiểm tra có link không (cột A)
            if not row_data or not row_data[0].strip():
                continue
            
            link = row_data[0].strip()
            
            # Kiểm tra cột Platform (cột B - index 1) có thiếu không
            platform_value = row_data[1] if len(row_data) > 1 else ''
            
            if not platform_value.strip():
                # Phát hiện platform từ URL sử dụng logic có sẵn
                site_type = detect_site_type(link)
                platform_name = get_platform_display_name(site_type)
                
                if platform_name != 'Unknown':
                    # Cập nhật platform vào cột B
                    sheet_handler.worksheet.update_cell(idx, 2, platform_name)  # Cột B (2)
                    updated_count += 1
        
        return updated_count
        
    except Exception as e:
        return 0

def group_links_by_site(links: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Phân nhóm links theo site type
    
    Args:
        links: Danh sách links từ Google Sheet
        
    Returns:
        dict: Dictionary với key là site type, value là danh sách links
    """
    # Tối ưu: Sử dụng defaultdict để tránh kiểm tra key tồn tại
    grouped = defaultdict(list)
    
    for link_data in links:
        site_type = detect_site_type(link_data['link'])
        grouped[site_type].append(link_data)
    
    return dict(grouped)

def clear_site_cache(site_type: str):
    """
    Xóa cache file của một site
    
    Args:
        site_type: Loại site ('tiktok', 'etsy', ...)
    """
    cache_files = {
        'tiktok': 'output/tiktok_cache.json',
        'etsy': 'output/etsy_cache.json'
    }
    
    cache_file = cache_files.get(site_type)
    if cache_file and os.path.exists(cache_file):
        try:
            os.remove(cache_file)
        except Exception as e:
            pass

def clear_log_files(log_dir='logs'):
    """Xóa tất cả file log sau khi đóng handlers"""
    import logging
    
    # Đóng tất cả logging handlers trước khi xóa file
    try:
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            handler.close()
            root_logger.removeHandler(handler)
    except:
        pass
    
    # Xóa file log
    if not os.path.exists(log_dir):
        return
    
    try:
        log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
        for log_file in log_files:
            log_path = os.path.join(log_dir, log_file)
            try:
                # Đợi một chút để đảm bảo file đã được đóng
                time.sleep(0.1)
                os.remove(log_path)
            except:
                pass
    except:
        pass

def create_shared_driver(config: Dict[str, Any]):
    """
    Tạo 1 driver chung cho TẤT CẢ scrapers
    
    Args:
        config: Cấu hình scraper
        
    Returns:
        WebDriver instance
    """
    import undetected_chromedriver as uc
    from fake_useragent import UserAgent
    import time
    
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            if config.get('use_chrome_profile', False):
                print("\n" + "=" * 60)
                print("🚨 VUI LÒNG ĐÓNG TẤT CẢ CỬA SỔ CHROME!")
                print("=" * 60)
                print("⏳ Đợi 3 giây để bạn đóng Chrome...")
                time.sleep(3)
            
            options = uc.ChromeOptions()
            
            # Headless mode
            if config.get('headless', False):
                options.add_argument('--headless=new')
            
            # Chrome profile
            if config.get('use_chrome_profile', False):
                user_data_dir = config.get('chrome_user_data_dir')
                profile_dir = config.get('chrome_profile_directory', 'Default')
                
                if user_data_dir:
                    options.add_argument(f'--user-data-dir={user_data_dir}')
                    options.add_argument(f'--profile-directory={profile_dir}')
            
            # Anti-detect options
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--start-maximized')
            options.add_argument('--disable-extensions')
            options.add_argument(f'user-agent={UserAgent().random}')
            
            # Khởi tạo driver
            driver = uc.Chrome(options=options, use_subprocess=True)
            
            # Chờ driver ổn định
            time.sleep(3)
            
            # Kiểm tra driver
            window_handles = driver.window_handles
            if not window_handles:
                raise Exception("Không có window handle nào")
            
            driver.switch_to.window(window_handles[0])
            _ = driver.current_url
            
            # Set timeout
            driver.set_page_load_timeout(config.get('page_load_timeout', 30))
            
            return driver
            
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"⚠️ Lỗi khởi tạo driver (lần {attempt + 1}/{max_retries}): {str(e)}")
                time.sleep(retry_delay)
                continue
            else:
                raise Exception(f"Không thể khởi tạo driver sau {max_retries} lần thử: {str(e)}")
    
    return None

def create_scraper(site_type: str, config: Dict[str, Any], shared_driver=None):
    """
    Tạo scraper tương ứng với site type
    
    Args:
        site_type: Loại site ('tiktok', 'etsy', ...)
        config: Cấu hình scraper
        shared_driver: Driver chung (nếu có)
        
    Returns:
        Scraper instance hoặc None nếu không hỗ trợ
    """
    if site_type == 'tiktok':
        return TikTokShopScraper(config, cache_file=None, shared_driver=shared_driver)
    elif site_type == 'etsy':
        return EtsyScraper(config, cache_file=None, shared_driver=shared_driver)
    else:
        return None

def process_row_by_row(sheet_handler, config, logger):
    """
    Xử lý từng hàng một: quét → crawl → cập nhật tất cả dữ liệu → hàng tiếp theo
    Logic mới: không quét hết rồi mới crawl, mà xử lý tuần tự từng hàng
    
    Args:
        sheet_handler: GoogleSheetHandler instance
        config: Dictionary cấu hình
        logger: Logger instance
        
    Returns:
        tuple: (total_success, total_failed)
    """
    print("🚀 Bắt đầu scrapers...")
    total_success = 0
    total_failed = 0
    processed_rows = set()  # Lưu các dòng đã xử lý trong session này
    row_count = 0
    
    # Tạo 1 driver chung cho TẤT CẢ scrapers
    shared_driver = None
    
    # Dictionary lưu scraper cho mỗi site type để tái sử dụng trong suốt phiên
    scrapers = {}

    def get_or_create_scraper(site_type: str):
        """
        Lấy scraper đang tồn tại hoặc tạo mới nếu cần.
        TẤT CẢ scrapers dùng CHUNG 1 driver.
        """
        nonlocal shared_driver
        
        # Nếu đã có scraper cho site_type này, return luôn
        existing_scraper = scrapers.get(site_type)
        if existing_scraper:
            return existing_scraper
        
        # Tạo shared driver nếu chưa có (chỉ tạo 1 lần duy nhất)
        if shared_driver is None:
            try:
                logger.info("🔧 Đang tạo trình duyệt chung...")
                shared_driver = create_shared_driver(config)
                if not shared_driver:
                    logger.error("Không thể tạo shared driver")
                    return None
                    
            except Exception as e:
                logger.error(f"Lỗi tạo shared driver: {e}")
                return None
        
        # Tạo scraper mới với shared driver
        try:
            new_scraper = create_scraper(site_type, config, shared_driver=shared_driver)
            if not new_scraper:
                return None
            scrapers[site_type] = new_scraper
            logger.info(f"✅ Đã tạo scraper {site_type} với driver chung")
            return new_scraper
        except Exception as create_err:
            logger.error(f"Lỗi khởi tạo scraper {site_type}: {create_err}")
            return None
    
    try:
        while True:
            # Lấy hàng tiếp theo còn thiếu dữ liệu (bao gồm cả các dòng chưa có platform)
            next_row = sheet_handler.get_next_row_with_missing_data(processed_rows)
            
            if not next_row:
                logger.info("Không còn hàng nào thiếu dữ liệu")
                break
            
            row = next_row['row']
            url = next_row['link']
            missing_fields = next_row['missing_fields']
            row_count += 1
            
            # Phát hiện site type
            site_type = detect_site_type(url)
            platform_name = get_platform_display_name(site_type)
            
            # Bỏ qua nếu là unknown
            if site_type == 'unknown':
                logger.warning(f"Hàng {row}: Không xác định được platform")
                processed_rows.add(row)
                total_failed += 1
                continue
            
            logger.info(f"Xử lý hàng {row} [{platform_name}]: {url}")
            
            scraper = get_or_create_scraper(site_type)
            if not scraper:
                logger.error(f"Không thể chuẩn bị scraper cho {site_type}")
                processed_rows.add(row)
                total_failed += 1
                continue
            
            # ✅ SHOW OVERLAY 1 LẦN DUY NHẤT (sau khi scraper navigate lần đầu)
            # Overlay sẽ show TRONG scrape_product của sản phẩm đầu tiên
            
            # Crawl dữ liệu từ web (luôn crawl lại, không dùng cache)
            # Pass missing_fields để chỉ scrape các field cần thiết
            try:
                logger.info(f"📋 Fields cần scrape: {missing_fields if missing_fields else 'TẤT CẢ'}")
                product_data = scraper.scrape_product(url, fields_to_scrape=missing_fields)
                
                # Đảm bảo sản phẩm có platform
                if product_data and not product_data.get('platform'):
                    product_data['platform'] = platform_name
                
                # Thêm platform vào danh sách missing_fields nếu chưa có
                if 'platform' not in missing_fields:
                    missing_fields.append('platform')
                
                # Kiểm tra có dữ liệu không
                if product_data and product_data.get('name'):
                    # Cập nhật TẤT CẢ các cột cần thiết vào Google Sheet
                    sheet_handler.update_product_info(row, product_data, missing_fields)
                    logger.info(f"Crawl thành công hàng {row}")
                    total_success += 1
                else:
                    logger.warning(f"Không lấy được dữ liệu từ hàng {row}")
                    total_failed += 1
                
                # Đóng tab hiện tại và tạo tab mới cho sản phẩm tiếp theo
                try:
                    driver = scraper.driver
                    if driver:
                        # KHÔNG reset overlay - giữ nguyên overlay đến cuối
                        
                        # Tối ưu: Đóng tab cũ và tạo tab mới hiệu quả hơn
                        current_handle = driver.current_window_handle
                        
                        # Tạo tab mới
                        driver.execute_script("window.open('about:blank', '_blank');")
                        
                        # Lấy tất cả handles và tìm handle mới (handle cuối cùng thường là tab mới)
                        handles = driver.window_handles
                        new_handle = handles[-1] if handles[-1] != current_handle else handles[0]
                        
                        # Chuyển sang tab mới trước khi đóng tab cũ
                        driver.switch_to.window(new_handle)
                        driver.switch_to.window(current_handle)
                        driver.close()
                        driver.switch_to.window(new_handle)
                        logger.info(f"Closed previous tab and opened new one")
                        
                        # ✅ Cập nhật driver reference cho overlay (KHÔNG show lại, chỉ update reference)
                        try:
                            from src.utils.screen_overlay import get_overlay
                            overlay = get_overlay()
                            if overlay and overlay.is_active:
                                # Chỉ cập nhật driver reference, KHÔNG gọi show()
                                overlay.driver = driver
                                logger.debug("✅ Đã cập nhật driver reference cho overlay")
                        except Exception as e:
                            logger.debug(f"Không thể cập nhật overlay driver: {e}")
                except Exception as e:
                    logger.warning(f"Lỗi khi đóng/mở tab: {str(e)}")
            
            except Exception as e:
                logger.error(f"Lỗi khi xử lý hàng {row}: {str(e)}")
                total_failed += 1
            
            # Đánh dấu đã xử lý
            processed_rows.add(row)
            
    finally:
        # ✅ HIDE OVERLAY 1 LẦN DUY NHẤT ở cuối (sau khi xử lý HẾT sản phẩm)
        try:
            from src.utils.screen_overlay import get_overlay
            overlay = get_overlay()
            if overlay and overlay.is_active:
                logger.info("🔒 Ẩn overlay sau khi hoàn thành tất cả sản phẩm...")
                overlay.hide()
                time.sleep(0.3)
        except Exception as e:
            logger.debug(f"Không thể ẩn overlay: {e}")
        
        # Cleanup scrapers
        for site_type, scraper in scrapers.items():
            try:
                scraper.close()
            except Exception as e:
                logger.error(f"Lỗi khi cleanup scraper {site_type}: {str(e)}")
        
        scrapers.clear()
        
        # Đóng shared driver (1 lần duy nhất)
        if shared_driver:
            try:
                logger.info("🔧 Đóng trình duyệt chung...")
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    try:
                        shared_driver.quit()
                    except (OSError, Exception):
                        pass
                shared_driver = None
            except Exception as e:
                logger.error(f"Lỗi khi đóng shared driver: {str(e)}")
    
    return total_success, total_failed

def main():
    """Hàm chính"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Multi-platform Product Scraper')
    parser.add_argument('--update-platforms-only', 
                       action='store_true', 
                       help='Chỉ cập nhật thông tin platform cho dữ liệu hiện có, không scraping')
    args = parser.parse_args()
    
    # Setup graceful shutdown handler
    def signal_handler(signum, frame):
        """Xử lý Ctrl+C gracefully"""
        try:
            from src.utils.screen_overlay import reset_overlay
            reset_overlay()
        except:
            pass
        try:
            clear_log_files()
        except:
            pass
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    
    # Đọc config
    try:
        config = load_config()
    except Exception as e:
        print(f"❌ Lỗi đọc config: {str(e)}")
        return
    
    # Setup logger
    logger = setup_logger(
        log_level=config['logging']['log_level'],
        log_file=config['logging']['log_file']
    )
    logger.info("Bắt đầu Multi-platform Product Scraper")
    
    # Khởi tạo Google Sheet Handler
    try:
        sheet_handler = GoogleSheetHandler(
            credentials_file=config['google_sheet']['credentials_file'],
            sheet_name=config['google_sheet']['sheet_name'],
            worksheet_name=config['google_sheet']['worksheet_name']
        )
    except Exception as e:
        logger.error(f"Không thể kết nối Google Sheet: {str(e)}")
        print(f"❌ Lỗi kết nối Google Sheet: {str(e)}")
        return
    
    # Xử lý trường hợp chỉ cập nhật platform
    if args.update_platforms_only:
        # Hàm này chỉ được gọi trong chế độ update-platforms-only
        def update_platforms_only():
            """Chỉ cập nhật platform cho tất cả các hàng, không crawl"""
            updated_count = 0
            processed_rows = set()
            row_count = 0
            
            while True:
                # Lấy hàng tiếp theo 
                next_row = sheet_handler.get_next_row_with_missing_data(processed_rows)
                
                if not next_row:
                    break
                    
                row = next_row['row']
                url = next_row['link']
                row_count += 1
                
                # Phát hiện platform từ URL
                site_type = detect_site_type(url)
                platform_name = get_platform_display_name(site_type)
                
                # Cập nhật platform vào sheet
                if platform_name != 'Unknown' and 'platform' in next_row['missing_fields']:
                    try:
                        sheet_handler.worksheet.update_cell(row, 2, platform_name)  # Cột B (2)
                        updated_count += 1
                    except Exception as e:
                        logger.error(f"Dòng {row}: Lỗi cập nhật platform: {str(e)}")
                
                processed_rows.add(row)
            
            return updated_count, row_count
            
        try:
            updated_count, total_rows = update_platforms_only()
            logger.info(f"Cập nhật platform: {updated_count}/{total_rows} hàng")
        except Exception as e:
            logger.error(f"Lỗi khi cập nhật platform: {str(e)}")
        
        # Xóa file log sau khi cập nhật platform xong
        clear_log_files()
        return
    logger.info("Bắt đầu xử lý với logic mới")
    
    # Gọi hàm xử lý từng hàng
    total_success, total_failed = process_row_by_row(sheet_handler, config['scraper'], logger)
    
    # Cleanup overlay instance
    try:
        from src.utils.screen_overlay import reset_overlay
        reset_overlay()
    except:
        pass
    
    # Tổng kết cuối cùng
    print(f"\n✅ Thành công: {total_success} | ❌ Thất bại: {total_failed}")
    logger.info(f"Hoàn thành! Tổng: {total_success} thành công, {total_failed} thất bại")
    
    # Xóa tất cả file log sau khi chạy xong
    clear_log_files()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        import logging
        logging.error(f"Lỗi không mong muốn: {str(e)}")
    finally:
        # Đảm bảo đóng tất cả overlay khi kết thúc
        try:
            from src.utils.screen_overlay import reset_overlay
            reset_overlay()
        except:
            pass
        
        # Xóa tất cả file log khi kết thúc (trong mọi trường hợp)
        try:
            clear_log_files()
        except:
            pass
            
        # Suppress cleanup exceptions
        import sys
        sys.stderr = open(os.devnull, 'w')