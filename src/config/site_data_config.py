#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Cấu hình selectors cho các sàn TMĐT - OPTIMIZED VERSION
⚡ Giảm số lượng selectors xuống tối thiểu để tăng tốc độ
⚡ Ưu tiên XPath chính xác từ testing thực tế
"""

from enum import Enum
from typing import Dict, List, Any


class SiteType(Enum):
    """Các loại sàn TMĐT"""
    TIKTOK = "tiktok"
    ETSY = "etsy"


class SelectorType(Enum):
    """Loại selector"""
    CSS = "css"
    XPATH = "xpath"


# ============================================================================
# COMMON SELECTORS - Selector dùng chung (FALLBACK cuối cùng)
# ============================================================================

COMMON_SELECTORS = {
    'link': [],
    'id': [],
    
    'category': [
        {
            'type': SelectorType.CSS,
            'selector': 'ol.breadcrumb',
            'description': 'Common breadcrumb'
        }
    ],
    
    'name': [
        {
            'type': SelectorType.CSS,
            'selector': 'h1',
            'description': 'Common h1'
        }
    ],
    
    'original_price': [],
    'discount': [],
    'price': [],
    'sold': [],
    'rating': [],
    'description': [],
    'images': [],
    'shop_name': [],
    'shop_rating': [],
    'shop_products_count': [],
    'shop_followers': []
}


# ============================================================================
# TIKTOK SHOP SELECTORS (Giữ nguyên - không thay đổi)
# ============================================================================

TIKTOK_SELECTORS = {
    'link': [],
    'id': [],
    
    'category': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/ol',
            'description': 'TikTok breadcrumb'
        }
    ],
    
    'name': [
        {
            'type': SelectorType.CSS,
            'selector': 'span[data-fmp="true"]',
            'description': 'TikTok name (data-fmp)'
        },
        {
            'type': SelectorType.CSS,
            'selector': 'h1',
            'description': 'Fallback h1'
        }
    ],
    
    'original_price': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[1]/span[3]',
            'description': 'TikTok original price'
        }
    ],
    
    'discount': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[1]/span[1]',
            'description': 'TikTok discount'
        }
    ],
    
    'price': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[1]/span[2]',
            'description': 'TikTok price'
        }
    ],
    
    'sold': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[4]/div[2]/span',
            'description': 'TikTok sold'
        }
    ],
    
    'rating': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[1]/div[4]/div[1]/span[1]',
            'description': 'TikTok rating'
        }
    ],
    
    'description': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div[3]/div[2]/div[2]/div',
            'description': 'TikTok description container (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div[3]/div/div[2]/div/div[1]',
            'description': 'TikTok description container (variant 2)'
        }
    ],
    
    'images': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div[1]/div[2]//img',
            'description': 'TikTok gallery images'
        }
    ],
    
    'shop_info': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/div[1]/div/div/div/div[2]/div/div[2]/div[2]/div/div[3]/div[1]/div',
            'description': 'TikTok shop container'
        }
    ],
    
    'shop_name': [
        {
            'type': SelectorType.CSS,
            'selector': 'span.shopName--mTOZGlPO',
            'description': 'TikTok shop name'
        }
    ],
    
    'shop_rating': [],
    'shop_products_count': [],
    'shop_followers': [],
    'shop_link': []
}


# ============================================================================
# ETSY SELECTORS - ⚡ SIMPLIFIED: Mỗi field chỉ 1-2 XPath
# ============================================================================

ETSY_SELECTORS = {
    'link': [],
    'id': [],
    
    # ✅ Category - XPath đến breadcrumb container
    'category': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[1]/div/div/div/ul',
            'description': '✓ Etsy breadcrumb ul (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div/div/div/ul',
            'description': '✓ Etsy breadcrumb ul (variant 2)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[1]/div/div[1]/div[2]/div[2]/div[3]/ul',
            'description': '✓ Etsy breadcrumb ul (variant 3)'
        }
    ],
    
    # ✅ Name - 1 XPath chính + 1 fallback
    'name': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[2]/div/div[5]/h1',
            'description': '✓ Etsy product name h1'
        },
        {
            'type': SelectorType.CSS,
            'selector': 'h1',
            'description': 'Fallback h1'
        }
    ],
    
    # ✅ Original Price - 2 XPath variants (OPTIONAL)
    'original_price': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[2]/div/div[2]/div/div/p[2]/span[2]',
            'description': '✓ Etsy original price (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[2]/div/div[2]/div/div/p[2]/span[2]',
            'description': '✓ Etsy original price (variant 2)'
        }
    ],
    
    # ✅ Discount - 3 XPath variants (OPTIONAL)
    'discount': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[2]/div/div[3]/div[1]/p',
            'description': '✓ Etsy discount % (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[2]/div/div[2]/div[1]/div/p[2]/span[2]',
            'description': '✓ Etsy discount % (variant 1 alternative)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[2]/div/div[3]/div[1]/p',
            'description': '✓ Etsy discount % (variant 2)'
        }
    ],
    
    # ✅ Price - 2 XPath variants
    'price': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[2]/div/div[2]/div/div/p[1]',
            'description': '✓ Etsy price (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[2]/div/div[2]/div/div/p[1]',
            'description': '✓ Etsy price (variant 2)'
        }
    ],
    
    # ✅ Sold - 2 XPath variants (OPTIONAL)
    'sold': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[2]/div/div[1]/div/p',
            'description': '✓ Etsy sold/cart info (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[2]/div/div[1]/div/p',
            'description': '✓ Etsy sold/cart info (variant 2)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[2]/div/div[1]/p',
            'description': '✓ Etsy sold/cart info (variant 3)'
        }
    ],
    
    # ✅ Rating - 2 XPath variants
    'rating': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[4]/div/div/div[2]/div[1]/div[1]/div/div/div[1]/div/p/span[1]',
            'description': '✓ Etsy rating (variant 1)',
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[6]/div/div/div[2]/div[1]/div[1]/div/div/div[1]/div/p/span[1]',
            'description': '✓ Etsy rating (variant 2)',
        }
    ],
    
    # ✅ Description - 2 XPath variants
    'description': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[3]/div/div[1]/div/div/div/div/div[3]/div[1]/p',
            'description': '✓ Etsy description (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[3]/div/div[1]/div/div/div/div/div[3]/div[1]/p',
            'description': '✓ Etsy description (variant 2)'
        }
    ],
    
    # ✅ Images - 3 XPath variants
    'images': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[1]/div/div[1]/div/div[2]/div[3]/ul//img',
            'description': '✓ Etsy images ul (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[1]/div/div[1]/div/div[2]/div[3]/ul//img',
            'description': '✓ Etsy images ul (variant 2)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[1]/div/div[1]/div[2]/div[2]/div[3]/ul//img',
            'description': '✓ Etsy images ul (variant 3 - breadcrumb path)'
        }
    ],
    
    # ✅ Shop Name - 3 XPath variants
    'shop_name': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[4]/div/div/div[4]/div[1]/div/div[1]/div[1]/div/a/p',
            'description': '✓ Etsy shop name (variant 1)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[4]/div/div/div[4]/div[1]/div/div[1]/div[2]/div/a/p',
            'description': '✓ Etsy shop name (variant 2)'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[6]/div/div/div[4]/div[1]/div/div[1]/div[2]/div/a/p',
            'description': '✓ Etsy shop name (variant 3)'
        }
    ],
    
    # ✅ Shop Rating - 3 XPath variants (chứa rating, sales, tenure)
    'shop_rating': [
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[4]/div/div/div[4]/div[1]/div/div[1]/div[3]',
            'description': '✓ Etsy shop info container (variant 1) - parse rating/sales/years'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[2]/div[1]/div/div/div/div[4]/div/div/div[4]/div[1]/div/div[1]/div[4]',
            'description': '✓ Etsy shop info container (variant 2) - parse rating/sales/years'
        },
        {
            'type': SelectorType.XPATH,
            'selector': '/html/body/main/div[3]/div[1]/div/div/div/div[6]/div/div/div[4]/div[1]/div/div[1]/div[4]',
            'description': '✓ Etsy shop info container (variant 3) - parse rating/sales/years'
        }
    ],
    
    # Không cần các field này
    'shop_products_count': [],
    'shop_followers': [],
    'shop_link': []
}


# ============================================================================
# MAPPING SITE -> SELECTORS
# ============================================================================

SITE_SELECTORS: Dict[SiteType, Dict[str, List[Dict[str, Any]]]] = {
    SiteType.TIKTOK: TIKTOK_SELECTORS,
    SiteType.ETSY: ETSY_SELECTORS,
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _merge_selectors(site_selectors: List[Dict[str, Any]], common_selectors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Merge site-specific selectors với common selectors
    Site-specific selectors sẽ được thử trước, common selectors làm fallback
    """
    return site_selectors + common_selectors


def get_selectors(site_type: SiteType, field: str) -> List[Dict[str, Any]]:
    """
    Lấy danh sách selectors cho một field của một sàn
    Tự động merge với common selectors
    
    ⚡ OPTIMIZED: Giảm số lượng selectors xuống tối thiểu
    """
    site_config = SITE_SELECTORS.get(site_type, {})
    site_selectors = site_config.get(field, [])
    
    # ⚡ CHỈ merge common nếu site_selectors RỖNG (tránh thêm fallback thừa)
    if not site_selectors:
        common_selectors = COMMON_SELECTORS.get(field, [])
        return common_selectors
    
    return site_selectors


def get_all_fields(site_type: SiteType) -> List[str]:
    """
    Lấy danh sách tất cả các fields có sẵn cho một sàn
    """
    site_config = SITE_SELECTORS.get(site_type, {})
    return list(site_config.keys())


def get_required_fields() -> List[str]:
    """
    Trả về danh sách các trường dữ liệu bắt buộc cần lấy
    """
    return [
        'link',
        'id',
        'category',
        'name',
        'original_price',
        'discount',
        'price',
        'sold',
        'rating',
        'description',
        'images',
        'shop_info'
    ]