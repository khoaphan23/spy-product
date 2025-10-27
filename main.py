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
from pathlib import Path

# Tắt tất cả warnings và exceptions khi cleanup
warnings.filterwarnings('ignore')
os.environ['PYTHONWARNINGS'] = 'ignore'

# Thêm thư mục src vào path
sys.path.insert(0, str(Path(__file__).parent))

from src.logging.logger_setup import setup_logger
from src.io.google_sheet_handler import GoogleSheetHandler
from src.scrapers.tiktok_shop_scraper import TikTokShopScraper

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
    
    # Lấy danh sách links (bỏ qua links đã có dấu ✓)
    links = sheet_handler.get_all_links(skip_processed=True)
    
    if not links:
        logger.warning("Không tìm thấy link nào cần xử lý")
        print("⚠️  Không có link nào cần xử lý")
        return
    
    print(f"📋 Tìm thấy {len(links)} link\n")
    logger.info(f"Tìm thấy {len(links)} link cần xử lý")
    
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
    
    # Xử lý từng link
    for idx, link_data in enumerate(links, 1):
        row = link_data['row']
        url = link_data['link']
        
        print(f"[{idx}/{len(links)}] {url[:60]}...")
        logger.info(f"[{idx}/{len(links)}] Xử lý dòng {row}: {url}")
        
        try:
            # Scrape với cache tự động (BaseScraper tự động kiểm tra cache)
            product_data = scraper.scrape_with_cache(url)
            
            # Kiểm tra xem có từ cache không
            is_from_cache = scraper.cache_handler.is_cached(url)
            
            # Kiểm tra có dữ liệu không
            if product_data and product_data.get('name'):
                # Cập nhật vào Google Sheet
                sheet_handler.update_product_info(row, product_data)
                sheet_handler.mark_as_processed(row, '✓')
                
                success_count += 1
                
                # Hiển thị thông báo ngắn gọn
                if is_from_cache:
                    cached_count += 1
                    print(f"    ✓ {product_data['name'][:50]}...")
                else:
                    print(f"    ✓ {product_data['name'][:50]}...")
                
            else:
                failed_count += 1
                sheet_handler.mark_as_processed(row, '❌')
                print(f"    ⚠️ Không lấy được dữ liệu")
                logger.warning(f"Không lấy được dữ liệu từ dòng {row}")
                
        except Exception as e:
            failed_count += 1
            logger.error(f"Lỗi khi xử lý dòng {row}: {str(e)}")
            print(f"    ❌ Lỗi")
            
            try:
                sheet_handler.mark_as_processed(row, '❌')
            except:
                pass
    
    # Đóng browser
    scraper.close()
    
    # Tổng kết
    print(f"\n✅ Thành công: {success_count} | ❌ Thất bại: {failed_count}")
    logger.info(f"Hoàn thành! Thành công: {success_count}, Cache: {cached_count}, Thất bại: {failed_count}")
    
    # Xóa file cache sau khi hoàn thành
    cache_file = 'output/tiktok_cache.json'
    if os.path.exists(cache_file):
        try:
            os.remove(cache_file)
            logger.info(f"Đã xóa file cache: {cache_file}")
        except Exception as e:
            logger.warning(f"Không thể xóa file cache: {str(e)}")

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