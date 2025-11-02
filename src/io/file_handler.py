import json
import csv
import os
import logging
from datetime import datetime

logger = logging.getLogger('TikTokScraper')

class FileHandler:
    """Class xử lý file JSON và CSV"""
    
    @staticmethod
    def save_to_json(data, filename='output/products.json'):
        """
        Lưu dữ liệu vào file JSON
        
        Args:
            data: Dữ liệu cần lưu (list hoặc dict)
            filename: Tên file
        """
        try:
            # Tạo thư mục nếu chưa tồn tại
            directory = os.path.dirname(filename)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Lưu file
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Đã lưu dữ liệu vào {filename}")
            
        except Exception as e:
            logger.error(f"Lỗi khi lưu JSON: {str(e)}")
    
    @staticmethod
    def save_to_csv(data, filename='output/products.csv'):
        """
        Lưu dữ liệu vào file CSV
        
        Args:
            data: List của dictionaries
            filename: Tên file
        """
        try:
            if not data:
                logger.warning("Không có dữ liệu để lưu")
                return
            
            # Tạo thư mục nếu chưa tồn tại
            directory = os.path.dirname(filename)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Chuyển đổi dữ liệu để xử lý list images
            processed_data = []
            for item in data:
                new_item = item.copy()
                
                # Chuyển list images thành string với dấu phân cách
                if 'images' in new_item and isinstance(new_item['images'], list):
                    # Tách thành các cột riêng: image_1, image_2, ...
                    images = new_item.pop('images')
                    for idx, img_url in enumerate(images[:10], 1):  # Tối đa 10 ảnh
                        new_item[f'image_{idx}'] = img_url
                
                processed_data.append(new_item)
            
            # Lấy tất cả các keys từ data đã xử lý
            all_keys = set()
            for item in processed_data:
                all_keys.update(item.keys())
            
            # Sắp xếp fieldnames theo thứ tự mới:
            # id, category, name, original_price, discount, price, sold, rating, description, shop_info, image_1, image_2, ...
            priority_fields = ['id', 'category', 'name', 'original_price', 'discount', 'price', 
                             'sold', 'rating', 'description', 'shop_info']
            image_fields = sorted([k for k in all_keys if k.startswith('image_')], 
                                key=lambda x: int(x.split('_')[1]))
            other_fields = sorted([k for k in all_keys if k not in priority_fields and not k.startswith('image_')])
            
            fieldnames = []
            for field in priority_fields:
                if field in all_keys:
                    fieldnames.append(field)
            fieldnames.extend(image_fields)
            fieldnames.extend(other_fields)
            
            # Lưu file
            with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(processed_data)
            
            logger.info(f"Đã lưu dữ liệu vào {filename}")
            
        except Exception as e:
            logger.error(f"Lỗi khi lưu CSV: {str(e)}")
    
    @staticmethod
    def load_from_json(filename):
        """
        Đọc dữ liệu từ file JSON
        
        Args:
            filename: Tên file
            
        Returns:
            Data từ file hoặc None nếu lỗi
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Đã đọc dữ liệu từ {filename}")
            return data
            
        except Exception as e:
            logger.error(f"Lỗi khi đọc JSON: {str(e)}")
            return None
    
    @staticmethod
    def append_to_json(new_data, filename='output/products.json'):
        """
        Thêm dữ liệu vào file JSON hiện có
        
        Args:
            new_data: Dữ liệu mới (dict)
            filename: Tên file
        """
        try:
            # Đọc dữ liệu cũ
            existing_data = []
            if os.path.exists(filename):
                existing_data = FileHandler.load_from_json(filename) or []
            
            # Thêm dữ liệu mới
            if isinstance(existing_data, list):
                existing_data.append(new_data)
            else:
                existing_data = [existing_data, new_data]
            
            # Lưu lại
            FileHandler.save_to_json(existing_data, filename)
            
        except Exception as e:
            logger.error(f"Lỗi khi append JSON: {str(e)}")
    
    @staticmethod
    def create_backup(data, prefix='backup'):
        """
        Tạo file backup với timestamp
        
        Args:
            data: Dữ liệu cần backup
            prefix: Prefix cho tên file
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'output/{prefix}_{timestamp}.json'
            FileHandler.save_to_json(data, filename)
            logger.info(f"Đã tạo backup: {filename}")
            
        except Exception as e:
            logger.error(f"Lỗi khi tạo backup: {str(e)}")