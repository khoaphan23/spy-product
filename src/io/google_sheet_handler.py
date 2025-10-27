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
            skip_processed: Bỏ qua các link đã xử lý (có dấu ✓ ở cột I)
        
        Returns:
            list: Danh sách các link và row index
        """
        try:
            # Lấy tất cả giá trị từ cột A (links)
            all_links = self.worksheet.col_values(1)
            
            # Lấy tất cả giá trị từ cột I (status) nếu cần kiểm tra
            status_col = []
            if skip_processed:
                try:
                    status_col = self.worksheet.col_values(9)  # Cột I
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
    
    def update_product_info(self, row, product_data):
        """
        Cập nhật thông tin sản phẩm vào Google Sheet
        
        Args:
            row: Số dòng cần cập nhật
            product_data: Dictionary chứa thông tin sản phẩm
        """
        try:
            # Mapping dữ liệu vào các cột
            # A: Link, B: Id, C: Name, D: Giá bán, E: Lượt bán, 
            # F: Sao sản phẩm, G: Mô tả, H: Link ảnh (mỗi ảnh 1 dòng)
            
            # Lấy danh sách ảnh và nối lại bằng xuống dòng (Shift+Enter trong Google Sheet)
            images = product_data.get('images', [])
            images_str = '\n'.join(images) if images else ''
            
            updates = [
                {
                    'range': f'B{row}',  # Id
                    'values': [[product_data.get('id', '')]]
                },
                {
                    'range': f'C{row}',  # Name
                    'values': [[product_data.get('name', '')]]
                },
                {
                    'range': f'D{row}',  # Giá bán
                    'values': [[product_data.get('price', '')]]
                },
                {
                    'range': f'E{row}',  # Lượt bán
                    'values': [[product_data.get('sold', '')]]
                },
                {
                    'range': f'F{row}',  # Sao sản phẩm
                    'values': [[product_data.get('rating', '')]]
                },
                {
                    'range': f'G{row}',  # Mô tả
                    'values': [[product_data.get('description', '')]]
                },
                {
                    'range': f'H{row}',  # Link ảnh (mỗi ảnh 1 dòng)
                    'values': [[images_str]]
                }
            ]
            
            # Batch update để tối ưu
            self.worksheet.batch_update(updates)
            
            logger.info(f"Đã cập nhật thông tin sản phẩm vào dòng {row} (bao gồm {len(images)} ảnh trong 1 ô)")
            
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
            self.worksheet.update_cell(row, 9, status)  # Cột I (9) - đã chuyển từ cột R
            logger.info(f"Đã đánh dấu dòng {row} là đã xử lý")
        except Exception as e:
            logger.error(f"Lỗi khi đánh dấu dòng {row}: {str(e)}")