import gspread
from google.oauth2.service_account import Credentials
import logging

logger = logging.getLogger('TikTokScraper')

class GoogleSheetHandler:
    """Class xử lý Google Sheet"""
    
    def __init__(self, credentials_file, sheet_name, worksheet_name):
        """
        Khởi tạo Google Sheet Handler
        
        Args:
            credentials_file: Đường dẫn file credentials JSON
            sheet_name: Tên Google Sheet
            worksheet_name: Tên worksheet (tab)
        """
        self.credentials_file = credentials_file
        self.sheet_name = sheet_name
        self.worksheet_name = worksheet_name
        self.worksheet = None
        self._connect()
    
    def _connect(self):
        """Kết nối đến Google Sheet"""
        try:
            # Định nghĩa scopes
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Xác thực
            creds = Credentials.from_service_account_file(
                self.credentials_file, 
                scopes=scopes
            )
            client = gspread.authorize(creds)
            
            # Mở sheet và worksheet
            sheet = client.open(self.sheet_name)
            self.worksheet = sheet.worksheet(self.worksheet_name)
            
            logger.info(f"Đã kết nối thành công đến Google Sheet: {self.sheet_name}")
            
        except Exception as e:
            logger.error(f"Lỗi khi kết nối Google Sheet: {str(e)}")
            raise
    
    def get_all_links(self, skip_processed=True):
        """
        Lấy tất cả links từ cột A (bắt đầu từ dòng 2)
        
        Args:
            skip_processed: Bỏ qua các link đã xử lý (có dấu ✓ ở cột M)
        
        Returns:
            list: Danh sách các link và row index
        """
        try:
            # Lấy tất cả giá trị từ cột A (links)
            all_links = self.worksheet.col_values(1)
            
            # Lấy tất cả giá trị từ cột M (status) nếu cần kiểm tra
            status_col = []
            if skip_processed:
                try:
                    status_col = self.worksheet.col_values(13)  # Cột M (13)
                except:
                    status_col = []
            
            # Bỏ qua header (dòng 1)
            links = []
            for idx, link in enumerate(all_links[1:], start=2):
                if link and link.strip():
                    # Kiểm tra status nếu cần
                    if skip_processed:
                        # Lấy status của dòng này (nếu có)
                        status = status_col[idx - 1] if (idx - 1) < len(status_col) else ''
                        
                        # Bỏ qua nếu đã xử lý (có dấu ✓)
                        if status.strip() == '✓':
                            logger.info(f"Bỏ qua dòng {idx} (đã xử lý): {link[:50]}...")
                            continue
                    
                    links.append({
                        'row': idx,
                        'link': link.strip()
                    })
            
            if skip_processed:
                logger.info(f"Đã lấy {len(links)} links chưa xử lý từ Google Sheet")
            else:
                logger.info(f"Đã lấy {len(links)} links từ Google Sheet")
            return links
            
        except Exception as e:
            logger.error(f"Lỗi khi lấy links từ Google Sheet: {str(e)}")
            return []
    
    def get_links_with_missing_data(self):
        """
        Lấy các links còn thiếu dữ liệu
        
        Returns:
            list: Danh sách các link cần cập nhật và các cột còn thiếu
        """
        try:
            # Lấy tất cả dữ liệu từ sheet
            all_data = self.worksheet.get_all_values()
            
            links_to_process = []
            
            # Bỏ qua header (dòng 1)
            for idx, row_data in enumerate(all_data[1:], start=2):
                # Kiểm tra có link không (cột A)
                if not row_data or not row_data[0].strip():
                    continue
                
                link = row_data[0].strip()
                
                # Định nghĩa các cột cần thiết (index bắt đầu từ 0)
                # B:ID(1), C:Category(2), D:Name(3), E:Giá gốc(4), F:Giảm giá(5), 
                # G:Giá bán(6), H:Lượt bán(7), I:Rating(8), J:Mô tả(9), 
                # K:Ảnh(10), L:Shop info(11)
                required_columns = {
                    'id': 1,           # Cột B
                    'category': 2,     # Cột C
                    'name': 3,         # Cột D
                    'original_price': 4,  # Cột E
                    'discount': 5,     # Cột F
                    'price': 6,        # Cột G
                    'sold': 7,         # Cột H
                    'rating': 8,       # Cột I
                    'description': 9,  # Cột J
                    'images': 10,      # Cột K
                    'shop_info': 11    # Cột L
                }
                
                # Kiểm tra cột nào còn thiếu
                missing_fields = []
                for field_name, col_idx in required_columns.items():
                    # Kiểm tra nếu cột chưa có dữ liệu
                    if col_idx >= len(row_data) or not row_data[col_idx].strip():
                        missing_fields.append(field_name)
                
                # Nếu có cột thiếu, thêm vào danh sách
                if missing_fields:
                    links_to_process.append({
                        'row': idx,
                        'link': link,
                        'missing_fields': missing_fields
                    })
                    logger.info(f"Dòng {idx} thiếu: {', '.join(missing_fields)}")
            
            logger.info(f"Tìm thấy {len(links_to_process)} links thiếu dữ liệu")
            return links_to_process
            
        except Exception as e:
            logger.error(f"Lỗi khi kiểm tra dữ liệu thiếu: {str(e)}")
            return []
    
    def update_product_info(self, row, product_data, missing_fields=None):
        """
        Cập nhật thông tin sản phẩm vào Google Sheet
        
        Args:
            row: Số dòng cần cập nhật
            product_data: Dictionary chứa thông tin sản phẩm
            missing_fields: List các field còn thiếu (nếu None thì update tất cả)
        """
        try:
            # Mapping dữ liệu vào các cột:
            # A: Link (không update)
            # B: ID
            # C: Category
            # D: Name
            # E: Giá gốc
            # F: Giảm giá
            # G: Giá bán thực tế
            # H: Lượt bán
            # I: Điểm đánh giá
            # J: Mô tả
            # K: Link ảnh (ngăn cách bằng ;)
            # L: Chi tiết shop (tên; điểm đánh giá; Món bán ra; Followers)
            
            # Lấy danh sách ảnh và nối lại bằng dấu ;
            images = product_data.get('images', [])
            images_str = ';'.join(images) if images else ''
            
            # Mapping field name -> column và value
            all_updates = {
                'id': {'range': f'B{row}', 'values': [[product_data.get('id', '')]]},
                'category': {'range': f'C{row}', 'values': [[product_data.get('category', '')]]},
                'name': {'range': f'D{row}', 'values': [[product_data.get('name', '')]]},
                'original_price': {'range': f'E{row}', 'values': [[product_data.get('original_price', '')]]},
                'discount': {'range': f'F{row}', 'values': [[product_data.get('discount', '')]]},
                'price': {'range': f'G{row}', 'values': [[product_data.get('price', '')]]},
                'sold': {'range': f'H{row}', 'values': [[product_data.get('sold', '')]]},
                'rating': {'range': f'I{row}', 'values': [[product_data.get('rating', '')]]},
                'description': {'range': f'J{row}', 'values': [[product_data.get('description', '')]]},
                'images': {'range': f'K{row}', 'values': [[images_str]]},
                'shop_info': {'range': f'L{row}', 'values': [[product_data.get('shop_info', '')]]}
            }
            
            # Nếu có danh sách missing_fields, chỉ update những cột đó
            if missing_fields:
                updates = [all_updates[field] for field in missing_fields if field in all_updates]
                logger.info(f"Cập nhật {len(updates)} cột thiếu vào dòng {row}: {', '.join(missing_fields)}")
            else:
                # Update tất cả
                updates = list(all_updates.values())
                logger.info(f"Cập nhật toàn bộ thông tin vào dòng {row}")
            
            # Batch update để tối ưu
            if updates:
                self.worksheet.batch_update(updates)
                logger.info(f"Đã cập nhật thành công dòng {row}")
            
        except Exception as e:
            logger.error(f"Lỗi khi cập nhật dòng {row}: {str(e)}")
            raise
    
    def mark_as_processed(self, row, status='✓'):
        """
        Đánh dấu dòng đã xử lý
        
        Args:
            row: Số dòng
            status: Ký tự đánh dấu
        """
        try:
            self.worksheet.update_cell(row, 13, status)  # Cột M (13)
            logger.info(f"Đã đánh dấu dòng {row} là đã xử lý")
        except Exception as e:
            logger.error(f"Lỗi khi đánh dấu dòng {row}: {str(e)}")