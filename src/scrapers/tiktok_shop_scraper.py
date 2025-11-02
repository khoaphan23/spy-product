#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Cải tiến: Mở mỗi sản phẩm trong popup window riêng
Overlay sẽ khóa đúng popup đó, không ảnh hưởng browser chính
"""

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
from src.utils.human_behavior import HumanBehavior
from src.utils.screen_overlay import get_overlay

warnings.filterwarnings('ignore', category=DeprecationWarning)

logger = logging.getLogger('TikTokScraper')


class TikTokShopScraper(BaseScraper):
    """Scraper cho TikTok Shop - Direct Mode (không tạo tab thừa)"""
    
    def __init__(self, config: Dict[str, Any], cache_file: str = 'output/tiktok_cache.json'):
        super().__init__(config, cache_file)
        self._setup_driver()
        
        # Khởi tạo human behavior simulator
        self.human = HumanBehavior(self.driver)
        
        # Biến lưu main window handle
        self.main_window = None
        
        logger.info("✅ Đã khởi tạo TikTok Scraper - Direct Mode")
    
    def _setup_driver(self):
        """Thiết lập Chrome driver với anti-detect"""
        try:
            # ⚠️ QUAN TRỌNG: Kiểm tra Chrome profile có đang mở không
            if self.config.get('use_chrome_profile', False):
                logger.warning("=" * 60)
                logger.warning("🚨 ĐANG SỬ DỤNG CHROME PROFILE")
                logger.warning("Vui lòng ĐÓNG TẤT CẢ CỬA SỔ CHROME trước khi chạy!")
                logger.warning("Nếu không, driver sẽ gặp lỗi 'target window already closed'")
                logger.warning("=" * 60)
                print("\n" + "=" * 60)
                print("🚨 VUI LÒNG ĐÓNG TẤT CẢ CỬA SỔ CHROME!")
                print("=" * 60)
                print("⏳ Đợi 3 giây để bạn đóng Chrome...")
                time.sleep(3)
            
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
            # Xóa remote-debugging-port để tránh conflict
            # options.add_argument('--remote-debugging-port=9222')
            options.add_argument(f'user-agent={UserAgent().random}')
            
            # Khởi tạo driver với auto version detection
            logger.info("🔧 Đang khởi tạo Chrome driver...")
            try:
                # Thử không chỉ định version (để auto detect)
                self.driver = uc.Chrome(options=options, use_subprocess=False)
                logger.info("✅ Khởi tạo driver thành công (auto-detect version)")
            except Exception as e:
                logger.warning(f"⚠️ Lỗi khởi tạo driver lần 1: {e}")
                # Thử với version 142 (phù hợp với Chrome 142.x)
                try:
                    logger.info("🔄 Thử lại với version_main=142...")
                    self.driver = uc.Chrome(
                        options=options, 
                        use_subprocess=False,
                        version_main=142
                    )
                    logger.info("✅ Khởi tạo driver thành công với version 142")
                except Exception as e2:
                    logger.warning(f"⚠️ Lỗi khởi tạo driver lần 2: {e2}")
                    # Fallback: thử với subprocess=True
                    logger.info("🔄 Thử lại với use_subprocess=True...")
                    self.driver = uc.Chrome(options=options, use_subprocess=True)
                    logger.info("✅ Khởi tạo driver thành công với subprocess=True")
            
            # Chờ driver ổn định trước khi thao tác
            logger.info("⏳ Đợi driver ổn định...")
            time.sleep(3)
            
            # Kiểm tra driver có sẵn sàng không
            try:
                current_url = self.driver.current_url
                logger.info(f"✅ Driver đã sẵn sàng, current URL: {current_url}")
            except Exception as e:
                logger.error(f"❌ Driver không sẵn sàng: {e}")
                raise Exception(f"Driver không khả dụng: {e}")
            
            # Set timeout
            self.driver.set_page_load_timeout(self.config.get('page_load_timeout', 30))
            
            # Không cần mở trang chủ vì ta dùng popup strategy
            # Driver sẽ ở data:, (Chrome default page) - nhanh và ổn định
            logger.info("✅ Driver sẵn sàng, sử dụng popup strategy")
            
            # Lưu main window handle
            try:
                self.main_window = self.driver.current_window_handle
                logger.info(f"✅ Main window handle: {self.main_window}")
            except Exception as e:
                logger.error(f"❌ Không lấy được window handle: {e}")
                raise
            
            logger.info("✅ Đã khởi tạo Chrome driver thành công")
            
        except Exception as e:
            logger.error(f"❌ Lỗi khi khởi tạo driver: {str(e)}")
            raise
    
    def _open_in_popup(self, url: str) -> bool:
        """
        Mở URL trực tiếp trên window hiện tại (không tạo popup thừa)
        
        Args:
            url: URL cần mở
            
        Returns:
            bool: True nếu thành công
        """
        try:
            # Đảm bảo main_window được set
            if not self.main_window:
                self.main_window = self.driver.current_window_handle
            
            # Set kích thước window
            window_width = 1200
            window_height = 900
            window_x = 100
            window_y = 50
            
            self.driver.set_window_size(window_width, window_height)
            self.driver.set_window_position(window_x, window_y)
            
            # Mở URL trực tiếp
            logger.info(f"🌐 Đang mở: {url}")
            self.driver.get(url)
            
            logger.info(f"✅ Đã mở trang: {window_width}x{window_height}")
            
            # Đợi trang load
            time.sleep(2)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Lỗi khi mở trang: {str(e)}")
            return False
    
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
        """
        Scrape sản phẩm trên window chính
        
        Args:
            url: URL sản phẩm
            
        Returns:
            dict: Thông tin sản phẩm
        """
        product_data = {
            'id': '',
            'category': '',
            'name': '',
            'original_price': '',
            'discount': '',
            'price': '',
            'sold': '',
            'rating': '',
            'reviews': '',
            'description': '',
            'images': [],
            'image_url': '',
            'shop_info': ''
        }
        
        try:
            # Lấy overlay instance
            overlay = get_overlay()
            
            logger.info(f"🔍 Bắt đầu scrape: {url}")
            
            # Mở trong popup window
            if not self._open_in_popup(url):
                logger.error("Không thể mở popup")
                return product_data
            
            # ⭐ HIỂN THỊ OVERLAY CHỈ CHE POPUP WINDOW ⭐
            overlay.show(driver=self.driver)
            logger.info("🔒 Đã khóa popup window")
            
            # ⭐ MÔ PHỎNG HÀNH VI NGƯỜI DÙNG THẬT ⭐
            self.human.act_like_human_before_scrape()
            
            # Product ID
            product_data['id'] = self._extract_product_id(url)
            
            # Category
            try:
                category_element = self.driver.find_element(By.XPATH, 
                    '/html/body/div[1]/div/div/div/div[2]/div/ol')
                category_text = category_element.text.strip()
                if category_text:
                    categories = [c.strip() for c in category_text.split('\n') if c.strip()]
                    product_data['category'] = ';'.join(categories)
                    logger.info(f"✓ Category: {product_data['category']}")
            except:
                logger.warning("⚠️ Không tìm thấy category")
            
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
            
            # Giá gốc
            try:
                original_price_element = self.driver.find_element(By.XPATH,
                    '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[1]/span[3]')
                original_price_text = original_price_element.text.strip()
                numbers = re.findall(r'\d+', original_price_text.replace('d', '').replace('dong', ''))
                if numbers:
                    product_data['original_price'] = '.'.join(numbers[:2]) if len(numbers) >= 2 else numbers[0]
                    logger.info(f"✓ Giá gốc: {product_data['original_price']}")
            except:
                logger.warning("⚠️ Không tìm thấy giá gốc")
            
            # Giảm giá (%)
            try:
                discount_element = self.driver.find_element(By.XPATH,
                    '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[1]/span[1]')
                discount_text = discount_element.text.strip()
                discount_match = re.search(r'(\d+)%', discount_text)
                if discount_match:
                    product_data['discount'] = discount_match.group(1) + '%'
                    logger.info(f"✓ Giảm giá: {product_data['discount']}")
            except:
                logger.warning("⚠️ Không tìm thấy giảm giá")
            
            # Giá bán thực tế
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
                                logger.info(f"✓ Giá bán thực tế: {product_data['price']}")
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
            
            # Shop info (tương tự code cũ...)
            try:
                shop_container = self.driver.find_element(By.XPATH,
                    '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[3]/div[1]/div')
                
                shop_full_text = shop_container.text.strip()
                lines = [l.strip() for l in shop_full_text.split('\n') if l.strip()]
                
                logger.info(f"📋 Shop raw lines: {lines}")
                
                shop_name = ''
                shop_rating = ''
                items_sold = ''
                followers = ''
                
                i = 0
                while i < len(lines):
                    line = lines[i]
                    
                    if line in ['Xem Shop', 'Chat ngay', 'View Shop', 'Chat Now']:
                        i += 1
                        continue
                    
                    # Tên shop (dòng đầu tiên không phải button, không phải số)
                    if not shop_name:
                        # Không phải rating, không phải label
                        if not re.match(r'^\d+\.\d+$', line) and 'Món bán ra' not in line and 'Followers' not in line:
                            shop_name = line
                            i += 1
                            continue
                    
                    # Rating (số dạng X.X, xuất hiện sau tên shop)
                    if shop_name and not shop_rating:
                        if re.match(r'^\d+\.\d+$', line):
                            shop_rating = line
                            i += 1
                            continue
                    
                    # Món bán ra - format: "53.1K Món bán ra"
                    if not items_sold:
                        # Tìm số + "Món bán ra" hoặc "Items Sold" trong cùng dòng
                        if 'Món bán ra' in line or 'Items Sold' in line:
                            # Tách số ra khỏi label
                            items_match = re.search(r'([\d.]+[kKmM]?\+?)\s*(?:Món bán ra|Items Sold)', line)
                            if items_match:
                                items_sold = items_match.group(1)
                                i += 1
                                continue
                    
                    # Followers - format: "2.9K+ Followers"
                    if not followers:
                        if 'Followers' in line:
                            # Tách số ra khỏi "Followers"
                            followers_match = re.search(r'([\d.]+[kKmM]?\+?)\s*Followers', line)
                            if followers_match:
                                followers = followers_match.group(1)
                                i += 1
                                continue
                    
                    i += 1
                
                # Ghép thông tin: Tên; Rating; Món bán; Followers
                shop_parts = []
                if shop_name:
                    shop_parts.append(shop_name)
                if shop_rating:
                    shop_parts.append(shop_rating)
                if items_sold:
                    shop_parts.append(items_sold)
                if followers:
                    shop_parts.append(followers)
                
                if shop_parts:
                    product_data['shop_info'] = ';'.join(shop_parts)
                    logger.info(f"✓ Chi tiết shop ({len(shop_parts)} phần): {product_data['shop_info']}")
                else:
                    logger.warning(f"⚠️ Không parse được shop info từ: {lines}")
                
            except Exception as e:
                logger.warning(f"⚠️ Không tìm thấy chi tiết shop: {str(e)}")
            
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
                                        if re.search(r'[a-zA-ZÀÁẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬĐÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰÝỲỶỸỴàáảãạăắằẳẵặâấầẩẫậđéèẻẽẹêếềểễệíìỉĩịóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵ]', text):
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