"""
价格计算工具
校园快递代取平台 - 配送费计算模块

定价规则：
- 小件：1元
- 大件：2元
- 紧急订单：用户自定义价格（适用于大件+重的情况）
"""

from decimal import Decimal, ROUND_HALF_UP


# 包裹类型常量
PACKAGE_SMALL = 'small'   # 小件
PACKAGE_LARGE = 'large'   # 大件
PACKAGE_URGENT = 'urgent' # 紧急订单（用户自定义价格）

# 固定价格配置
PRICE_SMALL = Decimal('1.00')  # 小件价格
PRICE_LARGE = Decimal('2.00')  # 大件价格
PRICE_URGENT_MIN = Decimal('3.00')  # 紧急订单最低价格
PRICE_URGENT_MAX = Decimal('50.00')  # 紧急订单最高价格


def get_price_by_package_type(package_type, custom_price=None):
    """
    根据包裹类型获取配送价格
    
    Args:
        package_type: 包裹类型 (small/large/urgent)
        custom_price: 自定义价格（仅紧急订单需要）
        
    Returns:
        Decimal: 配送价格
        
    Raises:
        ValueError: 包裹类型无效或紧急订单价格不合法
    """
    if package_type == PACKAGE_SMALL:
        return PRICE_SMALL
    
    elif package_type == PACKAGE_LARGE:
        return PRICE_LARGE
    
    elif package_type == PACKAGE_URGENT:
        if custom_price is None:
            raise ValueError('紧急订单必须设置自定义价格')
        
        custom_price = Decimal(str(custom_price))
        
        if custom_price < PRICE_URGENT_MIN:
            raise ValueError(f'紧急订单价格不能低于 {PRICE_URGENT_MIN} 元')
        
        if custom_price > PRICE_URGENT_MAX:
            raise ValueError(f'紧急订单价格不能高于 {PRICE_URGENT_MAX} 元')
        
        return custom_price.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    else:
        raise ValueError(f'无效的包裹类型: {package_type}')


def calculate_commission(price, commission_rate=Decimal('0.80')):
    """
    计算跑腿员佣金
    
    Args:
        price: 订单价格
        commission_rate: 佣金比例（默认 80%）
        
    Returns:
        Decimal: 佣金金额（保留两位小数）
    """
    price = Decimal(str(price))
    commission_rate = Decimal(str(commission_rate))
    
    commission = price * commission_rate
    commission = commission.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return commission


def get_package_type_display(package_type):
    """
    获取包裹类型的显示文本
    
    Args:
        package_type: 包裹类型
        
    Returns:
        str: 显示文本
    """
    display_map = {
        PACKAGE_SMALL: '小件',
        PACKAGE_LARGE: '大件',
        PACKAGE_URGENT: '紧急订单',
    }
    return display_map.get(package_type, '未知')
