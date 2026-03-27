"""
测试钱包余额验证问题
用于排查"余额不足"的bug
"""

import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from decimal import Decimal
from apps.users.models import User
from apps.wallet.models import Wallet
from apps.locations.models import ExpressStation, Dormitory


def test_wallet_balance():
    """测试钱包余额验证"""
    print("=" * 60)
    print("测试钱包余额验证")
    print("=" * 60)
    
    # 1. 查找测试用户（使用 mock_login 创建的用户）
    try:
        user = User.objects.filter(openid__startswith='mock_openid_').first()
        if not user:
            print("❌ 未找到测试用户，请先使用小程序模拟登录创建用户")
            return
        
        print(f"\n✅ 找到测试用户: {user.nickname} (ID: {user.id})")
        print(f"   - openid: {user.openid}")
        print(f"   - role: {user.role}")
    except Exception as e:
        print(f"❌ 查询用户失败: {e}")
        return
    
    # 2. 获取或创建钱包
    try:
        wallet, created = Wallet.objects.get_or_create(user=user)
        if created:
            print(f"\n✅ 创建了新钱包")
        else:
            print(f"\n✅ 找到现有钱包")
        
        print(f"\n钱包信息:")
        print(f"   - balance: {wallet.balance} (类型: {type(wallet.balance)})")
        print(f"   - frozen: {wallet.frozen} (类型: {type(wallet.frozen)})")
        print(f"   - available_balance: {wallet.available_balance} (类型: {type(wallet.available_balance)})")
    except Exception as e:
        print(f"❌ 获取钱包失败: {e}")
        return
    
    # 3. 测试不同价格的余额验证
    test_prices = [
        Decimal('1.00'),
        Decimal('2.00'),
        Decimal('5.00'),
        Decimal('10.00'),
        Decimal('500.00'),
        Decimal('501.00'),
    ]
    
    print(f"\n" + "=" * 60)
    print("测试余额验证逻辑")
    print("=" * 60)
    
    for price in test_prices:
        result = wallet.available_balance < price
        status = "❌ 余额不足" if result else "✅ 余额充足"
        print(f"\n订单价格: ¥{price}")
        print(f"   可用余额: ¥{wallet.available_balance}")
        print(f"   比较结果: {wallet.available_balance} < {price} = {result}")
        print(f"   验证状态: {status}")
    
    # 4. 测试充值功能
    print(f"\n" + "=" * 60)
    print("测试充值功能")
    print("=" * 60)
    
    if wallet.balance < Decimal('100.00'):
        try:
            print(f"\n当前余额不足 ¥100，执行充值...")
            recharge_amount = Decimal('500.00')
            transaction = wallet.recharge(recharge_amount, description='测试充值')
            print(f"✅ 充值成功")
            print(f"   - 充值金额: ¥{recharge_amount}")
            print(f"   - 充值后余额: ¥{wallet.balance}")
            print(f"   - 交易ID: {transaction.id}")
        except Exception as e:
            print(f"❌ 充值失败: {e}")
    else:
        print(f"✅ 当前余额充足: ¥{wallet.balance}")
    
    # 5. 检查站点和宿舍数据
    print(f"\n" + "=" * 60)
    print("检查基础数据")
    print("=" * 60)
    
    station_count = ExpressStation.objects.count()
    dormitory_count = Dormitory.objects.count()
    
    print(f"\n快递站数量: {station_count}")
    print(f"宿舍楼数量: {dormitory_count}")
    
    if station_count == 0 or dormitory_count == 0:
        print(f"\n⚠️  警告: 缺少基础数据，无法创建订单")
        print(f"   请在管理后台添加快递站和宿舍楼数据")
    else:
        station = ExpressStation.objects.first()
        dormitory = Dormitory.objects.first()
        print(f"\n示例快递站: {station.name} (ID: {station.id})")
        print(f"示例宿舍楼: {dormitory.name} (ID: {dormitory.id})")
    
    print(f"\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)


if __name__ == '__main__':
    test_wallet_balance()
