import logging
import os
from datetime import datetime

def setup_logger(log_level='INFO', log_file='logs/spy_product.log'):
    """
    Thiết lập logger cho ứng dụng
    
    Args:
        log_level: Mức độ log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Đường dẫn file log
    
    Returns:
        logger: Logger object
    """
    # Tạo thư mục logs nếu chưa tồn tại
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Tạo root logger để áp dụng cho tất cả loggers trong app
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Xóa handlers cũ nếu có
    if logger.handlers:
        logger.handlers.clear()
    
    # Format cho log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(getattr(logging, log_level.upper()))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler - TẮT để giảm output
    # console_handler = logging.StreamHandler()
    # console_handler.setLevel(getattr(logging, log_level.upper()))
    # console_handler.setFormatter(formatter)
    # logger.addHandler(console_handler)
    
    return logger