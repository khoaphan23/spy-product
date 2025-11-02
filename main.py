#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
TikTok Shop Product Scraper
Scrape thông tin sản phẩm từ TikTok Shop và lưu vào Google Sheet
"""

import configparser
import sys
import os
import warnings
import signal
from pathlib import Path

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
from src.utils.screen_overlay import get_overlay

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

def main():
    """Hàm chính"""
    
    # Setup graceful shutdown handler
    def signal_handler(signum, frame):
        """Xử lý Ctrl+C gracefully"""
        print("\n\n⚠️  Đang dừng chương trình...")
        try:
            from src.utils.screen_overlay import reset_overlay
            reset_overlay()
        except:
            pass
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    print("🚀 TikTok Shop Scraper")
    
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
    logger.info("Bắt đầu TikTok Shop Scraper")
    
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
    
    # Lấy danh sách links còn thiếu dữ liệu
    links = sheet_handler.get_links_with_missing_data()
    
    if not links:
        logger.info("Tất cả links đã có đủ dữ liệu!")
        print("✅ Tất cả links đã có đủ dữ liệu!")
        return
    
    print(f"📋 Tìm thấy {len(links)} link còn thiếu dữ liệu\n")
    logger.info(f"Tìm thấy {len(links)} link còn thiếu dữ liệu")
    
    # Khởi tạo scraper với cache tự động
    try:
        scraper = TikTokShopScraper(config['scraper'], cache_file='output/tiktok_cache.json')
    except Exception as e:
        logger.error(f"Không thể khởi tạo scraper: {str(e)}")
        print(f"❌ Lỗi khởi tạo scraper: {str(e)}")
        return
    
    # Biến đếm
    success_count = 0
    failed_count = 0
    cached_count = 0
    
    try:
        # Xử lý từng link
        for idx, link_data in enumerate(links, 1):
            row = link_data['row']
            url = link_data['link']
            missing_fields = link_data['missing_fields']
            
            # Hiển thị thông tin ngắn gọn trên 1 dòng
            print(f"[{idx}/{len(links)}] Dòng {row} - {url[:50]}...", end=" ")
            logger.info(f"[{idx}/{len(links)}] Xử lý dòng {row}: {url}")
            logger.info(f"    Các cột thiếu: {', '.join(missing_fields)}")
            
            try:
                # Scrape với cache tự động (BaseScraper tự động kiểm tra cache)
                product_data = scraper.scrape_with_cache(url)
                
                # Kiểm tra xem có từ cache không
                is_from_cache = scraper.cache_handler.is_cached(url)
                
                # Kiểm tra có dữ liệu không
                if product_data and product_data.get('name'):
                    # Cập nhật CHỈ những cột còn thiếu vào Google Sheet
                    sheet_handler.update_product_info(row, product_data, missing_fields)
                    
                    success_count += 1
                    
                    # Hiển thị kết quả ngắn gọn
                    cache_mark = "💾" if is_from_cache else "🌐"
                    print(f"✓ {cache_mark} Cập nhật {len(missing_fields)} cột")
                    if is_from_cache:
                        cached_count += 1
                    
                else:
                    failed_count += 1
                    print(f"⚠️ Không lấy được dữ liệu")
                    logger.warning(f"Không lấy được dữ liệu từ dòng {row}")
                    
            except Exception as e:
                failed_count += 1
                logger.error(f"Lỗi khi xử lý dòng {row}: {str(e)}")
                print(f"❌ Lỗi")
        
    finally:
        # Đóng browser
        scraper.close()
        
        # Cleanup overlay instance
        from src.utils.screen_overlay import reset_overlay
        reset_overlay()
    
    # Tổng kết
    print(f"\n✅ Thành công: {success_count} | ❌ Thất bại: {failed_count}")
    logger.info(f"Hoàn thành! Thành công: {success_count}, Cache: {cached_count}, Thất bại: {failed_count}")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã dừng chương trình!")
    except Exception as e:
        print(f"\n❌ Lỗi không mong muốn: {str(e)}")
    finally:
        # Suppress cleanup exceptions
        import sys
        sys.stderr = open(os.devnull, 'w')