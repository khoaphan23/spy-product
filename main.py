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
from pathlib import Path
from typing import Dict, List, Any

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
    url_lower = url.lower()
    
    if 'tiktok.com' in url_lower or 'tiktokshop' in url_lower:
        return 'tiktok'
    elif 'etsy.com' in url_lower:
        return 'etsy'
    else:
        return 'unknown'

def group_links_by_site(links: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Phân nhóm links theo site type
    
    Args:
        links: Danh sách links từ Google Sheet
        
    Returns:
        dict: Dictionary với key là site type, value là danh sách links
    """
    grouped = {
        'tiktok': [],
        'etsy': [],
        'unknown': []
    }
    
    for link_data in links:
        site_type = detect_site_type(link_data['link'])
        grouped[site_type].append(link_data)
    
    return grouped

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
            print(f"🗑️  Đã xóa cache cũ: {cache_file}")
        except Exception as e:
            print(f"⚠️  Không thể xóa cache {cache_file}: {str(e)}")

def clear_log_files(log_dir='logs'):
    if not os.path.exists(log_dir):
        return
    
    try:
        log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
        for log_file in log_files:
            log_path = os.path.join(log_dir, log_file)
            try:
                os.remove(log_path)
            except:
                pass
    except:
        pass

def create_scraper(site_type: str, config: Dict[str, Any]):
    """
    Tạo scraper tương ứng với site type
    
    Args:
        site_type: Loại site ('tiktok', 'etsy', ...)
        config: Cấu hình scraper
        
    Returns:
        Scraper instance hoặc None nếu không hỗ trợ
    """
    if site_type == 'tiktok':
        return TikTokShopScraper(config, cache_file=None)
    elif site_type == 'etsy':
        return EtsyScraper(config, cache_file=None)
    else:
        return None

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
    
    print("🚀 Multi-platform Product Scraper")
    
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
    
    # Lấy danh sách links còn thiếu dữ liệu
    links = sheet_handler.get_links_with_missing_data()
    
    if not links:
        logger.info("Tất cả links đã có đủ dữ liệu!")
        print("✅ Tất cả links đã có đủ dữ liệu!")
        return
    
    print(f"📋 Tìm thấy {len(links)} link còn thiếu dữ liệu")
    logger.info(f"Tìm thấy {len(links)} link còn thiếu dữ liệu")
    
    # Phân nhóm links theo site type
    grouped_links = group_links_by_site(links)
    
    # Hiển thị thống kê
    print(f"📊 Phân bổ: TikTok={len(grouped_links['tiktok'])}, Etsy={len(grouped_links['etsy'])}, Unknown={len(grouped_links['unknown'])}")
    logger.info(f"Phân bổ: TikTok={len(grouped_links['tiktok'])}, Etsy={len(grouped_links['etsy'])}, Unknown={len(grouped_links['unknown'])}")
    
    # Bỏ qua links unknown
    if grouped_links['unknown']:
        print(f"⚠️  Bỏ qua {len(grouped_links['unknown'])} link không xác định được site")
        logger.warning(f"Bỏ qua {len(grouped_links['unknown'])} link không xác định được site")
    
    # Biến đếm tổng
    total_success = 0
    total_failed = 0
    
    # Xử lý từng site type
    for site_type in ['tiktok', 'etsy']:
        site_links = grouped_links[site_type]
        
        if not site_links:
            continue
        
        site_name = site_type.upper()
        print(f"\n🛍️  Xử lý {site_name} ({len(site_links)} links)")
        logger.info(f"Bắt đầu xử lý {site_name} với {len(site_links)} links")
        
        # Xóa cache cũ trước khi cào (để đảm bảo dữ liệu mới nhất)
        clear_site_cache(site_type)
        
        # Khởi tạo scraper cho site type này
        try:
            scraper = create_scraper(site_type, config['scraper'])
            if not scraper:
                logger.error(f"Không hỗ trợ site type: {site_type}")
                print(f"❌ Không hỗ trợ site type: {site_type}")
                continue
        except Exception as e:
            logger.error(f"Không thể khởi tạo scraper cho {site_type}: {str(e)}")
            print(f"❌ Lỗi khởi tạo scraper cho {site_type}: {str(e)}")
            continue
        
        # Biến đếm cho site này
        site_success = 0
        site_failed = 0
        
        try:
            # Xử lý từng link của site này
            for idx, link_data in enumerate(site_links, 1):
                row = link_data['row']
                url = link_data['link']
                missing_fields = link_data['missing_fields']
                
                logger.info(f"[{idx}/{len(site_links)}] Xử lý dòng {row}: {url}")
                logger.info(f"    Các cột thiếu: {', '.join(missing_fields)}")
                
                try:
                    # Scrape trực tiếp (không dùng cache)
                    product_data = scraper.scrape_product(url)
                    
                    # Kiểm tra có dữ liệu không
                    if product_data and product_data.get('name'):
                        # Cập nhật CHỈ những cột còn thiếu vào Google Sheet
                        sheet_handler.update_product_info(row, product_data, missing_fields)
                        
                        site_success += 1
                        total_success += 1
                    else:
                        site_failed += 1
                        total_failed += 1
                        logger.warning(f"Không lấy được dữ liệu từ dòng {row}")
                        
                except Exception as e:
                    site_failed += 1
                    total_failed += 1
                    logger.error(f"Lỗi khi xử lý dòng {row}: {str(e)}")
            
            # Tổng kết cho site này
            print(f"✅ {site_name}: {site_success} thành công | ❌ {site_failed} thất bại")
            logger.info(f"Hoàn thành {site_name}: {site_success} thành công, {site_failed} thất bại")
            
        finally:
            # Đóng scraper cho site này
            try:
                scraper.close()
            except:
                pass
            
            # Xóa cache sau khi scrape xong (cleanup)
            clear_site_cache(site_type)
    
    # Cleanup overlay instance
    try:
        from src.utils.screen_overlay import reset_overlay
        reset_overlay()
    except:
        pass
    
    # Tổng kết cuối cùng
    print(f"\n{'='*60}")
    print(f"📊 TỔNG KẾT")
    print(f"{'='*60}")
    print(f"✅ Thành công: {total_success}")
    print(f"❌ Thất bại: {total_failed}")
    print(f"{'='*60}")
    logger.info(f"Hoàn thành! Tổng: {total_success} thành công, {total_failed} thất bại")
    
    # Xóa tất cả file log sau khi chạy xong
    clear_log_files()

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