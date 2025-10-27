#!/usr/bin/env python
# -*- coding: utf-8 -*-

import time
import random
import re
import logging
import warnings
from typing import Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from fake_useragent import UserAgent
import undetected_chromedriver as uc

from src.core.base_scraper import BaseScraper

# Tắt warnings không cần thiết
warnings.filterwarnings('ignore', category=DeprecationWarning)

logger = logging.getLogger('TikTokScraper')


class TikTokShopScraper(BaseScraper):
    """Scraper cho TikTok Shop"""
    
    def __init__(self, config: Dict[str, Any], cache_file: str = 'output/tiktok_cache.json'):
        super().__init__(config, cache_file)
        self._setup_driver()
    
    def _setup_driver(self):
        """Thiết lập Chrome driver với anti-detect"""
        try:
            options = uc.ChromeOptions()
            
            # Headless mode
            if self.config.get('headless', False):
                options.add_argument('--headless=new')
            
            # Chrome profile
            if self.config.get('use_chrome_profile', False):
                user_data_dir = self.config.get('chrome_user_data_dir')
                profile_dir = self.config.get('chrome_profile_directory', 'Default')
                
                if user_data_dir:
                    options.add_argument(f'--user-data-dir={user_data_dir}')
                    options.add_argument(f'--profile-directory={profile_dir}')
                    logger.info(f"Sử dụng Chrome profile: {profile_dir}")
                    logger.warning("Lưu ý: Đóng tất cả cửa sổ Chrome trước khi chạy!")
            
            # Anti-detect options
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--start-maximized')
            options.add_argument('--remote-debugging-port=9222')
            options.add_argument(f'user-agent={UserAgent().random}')
            
            # Khởi tạo driver
            self.driver = uc.Chrome(options=options, use_subprocess=False, version_main=None)
            time.sleep(1)
            
            # Set timeout
            self.driver.set_page_load_timeout(self.config.get('page_load_timeout', 30))
            logger.info("✅ Đã khởi tạo Chrome driver thành công")
            
        except Exception as e:
            logger.error(f"❌ Lỗi khi khởi tạo driver: {str(e)}")
            raise
    
    def _random_delay(self, min_sec: float = 1, max_sec: float = 2):
        """Delay ngẫu nhiên"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def _scroll_slowly(self):
        """Cuộn trang"""
        try:
            total_height = self.driver.execute_script("return document.body.scrollHeight")
            self.driver.execute_script(f"window.scrollTo(0, {total_height});")
            time.sleep(0.5)
        except:
            pass
    
    def _extract_product_id(self, url: str) -> str:
        """Trích xuất product ID từ URL"""
        try:
            match = re.search(r'/([0-9]+)\?', url)
            if match:
                return match.group(1)
            match = re.search(r'/([0-9]+)', url)
            if match:
                return match.group(1)
            return ""
        except:
            return ""
    
    def scrape_product(self, url: str) -> Dict[str, Any]:
        """Scrape thông tin sản phẩm từ URL"""
        product_data = {
            'id': '',
            'name': '',
            'price': '',
            'sold': '',
            'rating': '',
            'reviews': '',
            'description': '',
            'images': [],
            'image_url': ''
        }
        
        try:
            logger.info(f"🔍 Bắt đầu scrape: {url}")
            
            # Truy cập URL
            self.driver.get(url)
            self._random_delay(2, 3)
            self._scroll_slowly()
            self._random_delay(1, 2)
            
            # Product ID
            product_data['id'] = self._extract_product_id(url)
            
            # Tên sản phẩm
            try:
                name_element = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'h1[data-testid="product-title"]'))
                )
                product_data['name'] = name_element.text.strip()
                logger.info(f"✓ Tên: {product_data['name']}")
            except:
                try:
                    name_element = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                    product_data['name'] = name_element.text.strip()
                    logger.info(f"✓ Tên: {product_data['name']}")
                except:
                    logger.warning("⚠️ Không tìm thấy tên sản phẩm")
            
            # Giá
            try:
                large_numbers = self.driver.find_elements(By.XPATH, 
                    '//span[contains(@style, "font-size:36px") or contains(@style, "font-size: 36px")]')
                
                for elem in large_numbers:
                    main_number = elem.text.strip()
                    if main_number.isdigit():
                        try:
                            grandparent = elem.find_element(By.XPATH, './parent::*/parent::*')
                            full_text = grandparent.text.strip().replace('d', '').replace('dong', '').strip()
                            numbers = re.findall(r'\d+', full_text)
                            
                            if len(numbers) >= 2:
                                price = '.'.join(numbers[:2])
                            elif len(numbers) == 1:
                                price = numbers[0]
                            else:
                                continue
                            
                            price_digits = price.replace('.', '').replace(',', '')
                            if price_digits.isdigit() and int(price_digits) >= 1000:
                                product_data['price'] = price
                                logger.info(f"✓ Giá: {product_data['price']}")
                                break
                        except:
                            continue
            except:
                pass
            
            # Rating
            try:
                rating_elements = self.driver.find_elements(By.XPATH, '//span[contains(@class, "H2-Semibold")]')
                for elem in rating_elements:
                    rating_text = elem.text.strip()
                    if re.match(r'^\d+\.\d+$', rating_text):
                        rating_value = float(rating_text)
                        if 0 <= rating_value <= 5:
                            product_data['rating'] = rating_text
                            logger.info(f"✓ Rating: {product_data['rating']}")
                            break
            except:
                pass
            
            # Lượt bán
            try:
                sold_elements = self.driver.find_elements(By.XPATH, '//span[contains(@class, "H3-Regular")]')
                for elem in sold_elements:
                    sold_text = elem.text.strip()
                    if ('đã được bán' in sold_text or 'đã bán' in sold_text or 'sold' in sold_text.lower()):
                        sold_match = re.search(r'(\d+(?:[.,]\d+)?[kKmM]?)', sold_text)
                        if sold_match:
                            product_data['sold'] = sold_match.group(1)
                            logger.info(f"✓ Lượt bán: {product_data['sold']}")
                            break
            except:
                pass
            
            # Mô tả
            try:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.6);")
                time.sleep(1)
                
                best_description = None
                max_desc_length = 0
                
                # Method 1: XPath cụ thể
                xpath_patterns = [
                    '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div[3]/div/div[2]/div/div',
                    '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div[3]/div[2]/div[2]/div/div',
                    '//div[contains(@class, "overflow-hidden") and contains(@class, "transition-all")]',
                ]
                
                for xpath_pattern in xpath_patterns:
                    try:
                        desc_divs = self.driver.find_elements(By.XPATH, xpath_pattern)
                        for div in desc_divs:
                            try:
                                div_text = div.text.strip()
                                if div_text and len(div_text) > 30:
                                    if not any(kw in div_text for kw in ['Product description', 'Mô tả sản phẩm', 'Xem thêm']):
                                        if len(div_text) > max_desc_length:
                                            max_desc_length = len(div_text)
                                            best_description = div_text
                            except:
                                continue
                    except:
                        continue
                
                # Method 2: Scan div
                if not best_description:
                    try:
                        all_divs = self.driver.find_elements(By.TAG_NAME, 'div')
                        for div in all_divs:
                            try:
                                text = div.text.strip()
                                if text and 50 < len(text) < 3000:
                                    ui_keywords = ['Add to cart', 'Buy now', 'Chat now', 'Follow', 'Shop', 
                                                   'Rating', 'Free shipping', 'Thêm vào giỏ', 'Mua ngay', 'Đánh giá']
                                    if not any(kw in text for kw in ui_keywords):
                                        if re.search(r'[a-zA-Zàáảãạăắằẳẵặâấầẩẫậđéèẻẽẹêếềểễệíìỉĩịóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵ]', text):
                                            if len(text) > max_desc_length:
                                                max_desc_length = len(text)
                                                best_description = text
                            except:
                                continue
                    except:
                        pass
                
                # Lọc mô tả
                if best_description:
                    for marker in ['Mô tả sản phẩm', 'Product description']:
                        if marker in best_description:
                            parts = best_description.split(marker, 1)
                            if len(parts) > 1:
                                clean_desc = parts[1].strip()
                                if clean_desc.endswith('Video'):
                                    clean_desc = clean_desc[:-5].strip()
                                if len(clean_desc) > 30:
                                    best_description = clean_desc
                                    break
                    
                    product_data['description'] = best_description
                    logger.info(f"✓ Mô tả: {len(best_description)} ký tự")
            except:
                pass
            
            # Ảnh
            try:
                self.driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(0.5)
                
                images_list = []
                try:
                    image_container = self.driver.find_element(By.XPATH, 
                        '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div[1]')
                    images_in_container = image_container.find_elements(By.TAG_NAME, 'img')
                    
                    for img in images_in_container:
                        src = img.get_attribute('src')
                        if src and ('ibyteimg.com' in src or 'tiktok' in src.lower()):
                            if src not in images_list:
                                images_list.append(src)
                    
                    if images_list:
                        logger.info(f"✓ Tìm thấy {len(images_list)} ảnh")
                except:
                    pass
                
                if images_list:
                    product_data['images'] = images_list
                    product_data['image_url'] = images_list[0]
                    
            except:
                pass
            
            logger.info(f"✅ Scrape thành công: {product_data['name']}")
            
            # Delay
            delay = self.config.get('delay_between_requests', 2)
            self._random_delay(delay, delay + 1)
            
        except Exception as e:
            logger.error(f"❌ Lỗi khi scrape {url}: {str(e)}")
        
        return product_data
    
    def close(self):
        """Đóng browser"""
        try:
            if hasattr(self, 'driver') and self.driver:
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    try:
                        self.driver.quit()
                    except (OSError, Exception):
                        pass
                self.driver = None
                logger.info("✅ Đã đóng browser")
        except:
            pass
    
    def __del__(self):
        """Destructor - đảm bảo browser được đóng"""
        import sys
        try:
            if hasattr(self, 'driver') and self.driver:
                # Redirect stderr để ẩn hoàn toàn exception message
                old_stderr = sys.stderr
                try:
                    sys.stderr = open('nul', 'w') if sys.platform == 'win32' else open('/dev/null', 'w')
                    self.driver.quit()
                except:
                    pass
                finally:
                    if sys.stderr != old_stderr:
                        try:
                            sys.stderr.close()
                        except:
                            pass
                        sys.stderr = old_stderr
                self.driver = None
        except:
            pass
