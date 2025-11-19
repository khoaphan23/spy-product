#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from src.io.cache_handler import CacheHandler

logger = logging.getLogger('TikTokScraper')


class BaseScraper(ABC):
    """Base class cho tất cả scraper với tích hợp cache tự động"""
    
    def __init__(self, config: Dict[str, Any], cache_file: Optional[str] = 'output/cache.json', shared_driver=None):
        self.config = config
        self.cache_handler = CacheHandler(cache_file)
        self.driver = shared_driver  # Dùng shared driver nếu có
        self.is_shared_driver = shared_driver is not None
        logger.info(f"Khởi tạo {self.__class__.__name__}" + (" với shared driver" if self.is_shared_driver else ""))
    
    @abstractmethod
    def _setup_driver(self):
        """Thiết lập driver - mỗi scraper cần implement"""
        pass
    
    @abstractmethod
    def scrape_product(self, url: str) -> Dict[str, Any]:
        """Scrape sản phẩm từ URL - mỗi scraper cần implement"""
        pass
    
    def scrape_with_cache(self, url: str, force_refresh: bool = False) -> Optional[Dict[str, Any]]:
        """Scrape với cache tự động"""
        # Kiểm tra cache
        if not force_refresh and self.cache_handler.is_cached(url):
            logger.info(f"💾 Sử dụng cache cho: {url[:50]}...")
            cached_item = self.cache_handler.get_cached_data(url)
            return cached_item.get('product_data')
        
        # Scrape mới
        logger.info(f"🔍 Scraping mới: {url[:50]}...")
        product_data = self.scrape_product(url)
        
        # Lưu cache
        if product_data and product_data.get('name'):
            self.cache_handler.add_to_cache(url, product_data)
        
        return product_data
    
    def clear_cache(self):
        """Xóa cache"""
        self.cache_handler.clear_cache()
        logger.info("✅ Đã xóa cache")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Lấy thống kê cache"""
        return self.cache_handler.get_cache_stats()
    
    @abstractmethod
    def close(self):
        """Đóng driver - mỗi scraper cần implement"""
        pass
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
