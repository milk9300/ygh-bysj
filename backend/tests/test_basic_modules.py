"""
基础模块验证测试
校园快递代取平台 - 检查点 5 验证测试
"""

import pytest
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """用户模型测试"""
    
    def test_create_user_with_openid(self):
        """测试通过 openid 创建用户"""
        user = User.objects.create_user(
            openid='test_openid_123',
            nickname='测试用户'
        )
        assert user.openid == 'test_openid_123'
        assert user.nickname == '测试用户'
        assert user.role == 0  # 默认为普通用户
    
    def test_user_profile_incomplete(self):
        """测试用户信息不完整检查"""
        user = User.objects.create_user(
            openid='test_openid_456',
            nickname='测试用户2'
        )
        # 没有手机号和宿舍信息，应该不完整
        assert user.is_profile_complete is False
    
    def test_create_superuser(self):
        """测试创建管理员用户"""
        admin = User.objects.create_superuser(
            username='admin',
            password='admin123'
        )
        assert admin.role == 2  # 管理员角色
        assert admin.is_staff is True
        assert admin.is_superuser is True


@pytest.mark.django_db
class TestLocationModels:
    """地点模型测试"""
    
    def test_create_express_station(self):
        """测试创建快递站点"""
        from apps.locations.models import ExpressStation
        
        station = ExpressStation.objects.create(
            name='菜鸟驿站',
            address='校园东门'
        )
        assert station.name == '菜鸟驿站'
        assert station.is_active is True
    
    def test_create_dormitory(self):
        """测试创建宿舍楼"""
        from apps.locations.models import Dormitory
        
        dorm = Dormitory.objects.create(
            name='1号楼',
            area='东区'
        )
        assert dorm.name == '1号楼'
        assert dorm.area == '东区'
        assert dorm.is_active is True
    
    def test_create_price_rule(self):
        """测试创建价格规则（简化版，仅佣金比例）"""
        from apps.locations.models import PriceRule
        
        rule = PriceRule.objects.create(
            name='测试规则',
            commission_rate=Decimal('0.80')
        )
        assert rule.name == '测试规则'
        assert rule.is_active is True
        assert rule.commission_rate == Decimal('0.80')
    
    def test_get_active_price_rule(self):
        """测试获取激活的价格规则"""
        from apps.locations.models import PriceRule
        
        # 创建一个激活的规则
        rule = PriceRule.objects.create(
            name='激活规则',
            commission_rate=Decimal('0.80'),
            is_active=True
        )
        
        active_rule = PriceRule.get_active_rule()
        assert active_rule is not None
        assert active_rule.id == rule.id


@pytest.mark.django_db
class TestWalletModel:
    """钱包模型测试"""
    
    def test_create_wallet(self):
        """测试创建钱包"""
        from apps.wallet.models import Wallet
        
        user = User.objects.create_user(
            openid='wallet_test_user',
            nickname='钱包测试用户'
        )
        wallet = Wallet.objects.create(user=user)
        
        assert wallet.balance == Decimal('0.00')
        assert wallet.frozen == Decimal('0.00')
        assert wallet.available_balance == Decimal('0.00')
    
    def test_wallet_recharge(self):
        """测试钱包充值"""
        from apps.wallet.models import Wallet, Transaction
        
        user = User.objects.create_user(
            openid='recharge_test_user',
            nickname='充值测试用户'
        )
        wallet = Wallet.objects.create(user=user)
        
        # 充值 100 元
        transaction = wallet.recharge(Decimal('100.00'), '测试充值')
        
        assert wallet.balance == Decimal('100.00')
        assert transaction.type == Transaction.TYPE_RECHARGE
        assert transaction.amount == Decimal('100.00')
    
    def test_wallet_pay(self):
        """测试钱包支付"""
        from apps.wallet.models import Wallet, Transaction
        
        user = User.objects.create_user(
            openid='pay_test_user',
            nickname='支付测试用户'
        )
        wallet = Wallet.objects.create(user=user, balance=Decimal('100.00'))
        
        # 支付 30 元
        transaction = wallet.pay(Decimal('30.00'), description='测试支付')
        
        assert wallet.balance == Decimal('70.00')
        assert transaction.type == Transaction.TYPE_PAYMENT
        assert transaction.amount == Decimal('-30.00')
    
    def test_wallet_pay_insufficient_balance(self):
        """测试余额不足时支付失败"""
        from apps.wallet.models import Wallet
        
        user = User.objects.create_user(
            openid='insufficient_test_user',
            nickname='余额不足测试用户'
        )
        wallet = Wallet.objects.create(user=user, balance=Decimal('10.00'))
        
        # 尝试支付 30 元，应该失败
        with pytest.raises(ValueError, match='余额不足'):
            wallet.pay(Decimal('30.00'))


@pytest.mark.django_db
class TestPricingUtils:
    """价格计算工具测试"""
    
    def test_small_package_price(self):
        """测试小件价格"""
        from utils.pricing import get_price_by_package_type, PACKAGE_SMALL
        
        price = get_price_by_package_type(PACKAGE_SMALL)
        assert price == Decimal('1.00')
    
    def test_large_package_price(self):
        """测试大件价格"""
        from utils.pricing import get_price_by_package_type, PACKAGE_LARGE
        
        price = get_price_by_package_type(PACKAGE_LARGE)
        assert price == Decimal('2.00')
    
    def test_urgent_package_price(self):
        """测试紧急订单价格"""
        from utils.pricing import get_price_by_package_type, PACKAGE_URGENT
        
        # 自定义价格 10 元
        price = get_price_by_package_type(PACKAGE_URGENT, custom_price=10.00)
        assert price == Decimal('10.00')
    
    def test_urgent_package_min_price(self):
        """测试紧急订单最低价格限制"""
        from utils.pricing import get_price_by_package_type, PACKAGE_URGENT
        
        # 价格低于最低限制应该报错
        with pytest.raises(ValueError, match='不能低于'):
            get_price_by_package_type(PACKAGE_URGENT, custom_price=1.00)
    
    def test_urgent_package_max_price(self):
        """测试紧急订单最高价格限制"""
        from utils.pricing import get_price_by_package_type, PACKAGE_URGENT
        
        # 价格高于最高限制应该报错
        with pytest.raises(ValueError, match='不能高于'):
            get_price_by_package_type(PACKAGE_URGENT, custom_price=100.00)
    
    def test_urgent_package_requires_price(self):
        """测试紧急订单必须设置价格"""
        from utils.pricing import get_price_by_package_type, PACKAGE_URGENT
        
        with pytest.raises(ValueError, match='必须设置'):
            get_price_by_package_type(PACKAGE_URGENT)
    
    def test_calculate_commission(self):
        """测试佣金计算"""
        from utils.pricing import calculate_commission
        
        commission = calculate_commission(
            price=Decimal('10.00'),
            commission_rate=Decimal('0.80')
        )
        assert commission == Decimal('8.00')
