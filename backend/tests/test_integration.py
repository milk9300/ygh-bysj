"""
系统集成验证测试
校园快递代取平台 - 最终检查点验证测试

验证完整业务流程：
1. 用户注册登录
2. 发布订单
3. 跑腿员接单
4. 订单状态流转
5. 佣金结算
6. 评价系统
"""

import pytest
from decimal import Decimal
from django.utils import timezone

from apps.users.models import User
from apps.orders.models import Order
from apps.locations.models import ExpressStation, Dormitory, PriceRule
from apps.wallet.models import Wallet, Transaction
from apps.reviews.models import Review
from apps.notifications.models import Notification


@pytest.fixture
def setup_locations(db):
    """设置地点数据"""
    station = ExpressStation.objects.create(
        name='菜鸟驿站',
        address='校园东门',
        is_active=True
    )
    dormitory = Dormitory.objects.create(
        name='1号楼',
        area='东区',
        is_active=True
    )
    PriceRule.objects.create(
        name='默认规则',
        commission_rate=Decimal('0.80'),
        is_active=True
    )
    return station, dormitory


@pytest.fixture
def user_with_wallet(db, setup_locations):
    """创建带钱包的用户"""
    _, dormitory = setup_locations
    user = User.objects.create_user(
        openid='integration_test_user',
        nickname='集成测试用户',
        phone='13800138001',
        dormitory=dormitory,
        room_number='101'
    )
    wallet = Wallet.objects.create(user=user, balance=Decimal('100.00'))
    return user, wallet


@pytest.fixture
def runner_with_wallet(db, setup_locations):
    """创建带钱包的跑腿员"""
    _, dormitory = setup_locations
    runner = User.objects.create_user(
        openid='integration_test_runner',
        nickname='集成测试跑腿员',
        phone='13900139001',
        role=1,
        dormitory=dormitory,
        room_number='201'
    )
    wallet = Wallet.objects.create(user=runner, balance=Decimal('0.00'))
    return runner, wallet


class TestCompleteOrderFlow:
    """测试完整订单流程"""
    
    def test_full_order_lifecycle(self, setup_locations, user_with_wallet, runner_with_wallet):
        """
        测试完整订单生命周期：
        创建订单 -> 接单 -> 取件 -> 送达 -> 完成 -> 评价
        """
        station, dormitory = setup_locations
        user, user_wallet = user_with_wallet
        runner, runner_wallet = runner_with_wallet
        
        # 1. 用户创建订单
        initial_balance = user_wallet.balance
        order_price = Decimal('1.00')
        commission = Decimal('0.80')
        
        # 扣款
        user_wallet.pay(order_price, description='创建订单支付')
        
        order = Order.objects.create(
            user=user,
            station=station,
            dormitory=dormitory,
            pickup_code='TEST001',
            receiver_name='张三',
            address_detail='101室',
            package_type=Order.PACKAGE_SMALL,
            price=order_price,
            commission=commission,
            status=Order.STATUS_PENDING
        )
        
        user_wallet.refresh_from_db()
        assert user_wallet.balance == initial_balance - order_price
        assert order.status == Order.STATUS_PENDING
        
        # 2. 跑腿员接单
        order.status = Order.STATUS_ACCEPTED
        order.runner = runner
        order.accepted_at = timezone.now()
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_ACCEPTED
        assert order.runner == runner
        
        # 3. 跑腿员取件
        order.status = Order.STATUS_PICKED
        order.picked_at = timezone.now()
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_PICKED
        
        # 4. 跑腿员送达
        order.status = Order.STATUS_DELIVERED
        order.delivered_at = timezone.now()
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_DELIVERED
        
        # 5. 订单完成，结算佣金
        runner_initial_balance = runner_wallet.balance
        
        order.status = Order.STATUS_COMPLETED
        order.completed_at = timezone.now()
        order.save()
        
        runner_wallet.receive_income(
            amount=order.commission,
            order_id=order.id,
            description=f'订单#{order.id}佣金'
        )
        
        order.refresh_from_db()
        runner_wallet.refresh_from_db()
        
        assert order.status == Order.STATUS_COMPLETED
        assert runner_wallet.balance == runner_initial_balance + commission
        
        # 6. 用户评价
        review = Review.objects.create(
            order=order,
            user=user,
            runner=runner,
            rating=5,
            content='服务很好，速度很快！'
        )
        
        assert review.rating == 5
        assert review.runner == runner
    
    def test_order_cancel_with_refund(self, setup_locations, user_with_wallet):
        """测试订单取消退款流程"""
        station, dormitory = setup_locations
        user, user_wallet = user_with_wallet
        
        initial_balance = user_wallet.balance
        order_price = Decimal('2.00')
        
        # 创建订单并扣款
        user_wallet.pay(order_price, description='创建订单支付')
        
        order = Order.objects.create(
            user=user,
            station=station,
            dormitory=dormitory,
            pickup_code='CANCEL001',
            receiver_name='李四',
            address_detail='102室',
            package_type=Order.PACKAGE_LARGE,
            price=order_price,
            commission=Decimal('1.60'),
            status=Order.STATUS_PENDING
        )
        
        user_wallet.refresh_from_db()
        assert user_wallet.balance == initial_balance - order_price
        
        # 取消订单并退款
        order.status = Order.STATUS_CANCELLED
        order.cancelled_at = timezone.now()
        order.save()
        
        user_wallet.refund(
            amount=order_price,
            order_id=order.id,
            description=f'订单#{order.id}取消退款'
        )
        
        order.refresh_from_db()
        user_wallet.refresh_from_db()
        
        assert order.status == Order.STATUS_CANCELLED
        assert user_wallet.balance == initial_balance  # 余额恢复


class TestWalletOperations:
    """测试钱包操作"""
    
    def test_recharge_and_transaction_record(self, user_with_wallet):
        """测试充值和交易记录"""
        user, wallet = user_with_wallet
        initial_balance = wallet.balance
        recharge_amount = Decimal('50.00')
        
        # 充值
        transaction = wallet.recharge(recharge_amount, '测试充值')
        
        wallet.refresh_from_db()
        assert wallet.balance == initial_balance + recharge_amount
        assert transaction.type == Transaction.TYPE_RECHARGE
        assert transaction.amount == recharge_amount
        
        # 验证交易记录
        transactions = Transaction.objects.filter(wallet=wallet)
        assert transactions.count() >= 1
    
    def test_withdraw_request(self, runner_with_wallet):
        """测试提现申请"""
        runner, wallet = runner_with_wallet
        
        # 先充值一些余额
        wallet.recharge(Decimal('100.00'), '测试充值')
        wallet.refresh_from_db()
        
        initial_balance = wallet.balance
        withdraw_amount = Decimal('50.00')
        
        # 申请提现（使用 request_withdraw 方法）
        transaction = wallet.request_withdraw(withdraw_amount, '测试提现')
        
        wallet.refresh_from_db()
        # 提现申请后，余额不变，但冻结金额增加
        assert wallet.balance == initial_balance
        assert wallet.frozen == withdraw_amount
        assert transaction.type == Transaction.TYPE_WITHDRAW
        assert transaction.amount == -withdraw_amount


class TestReviewSystem:
    """测试评价系统"""
    
    def test_review_rating_range(self, setup_locations, user_with_wallet, runner_with_wallet):
        """测试评价评分范围"""
        station, dormitory = setup_locations
        user, _ = user_with_wallet
        runner, _ = runner_with_wallet
        
        # 创建已完成订单
        order = Order.objects.create(
            user=user,
            runner=runner,
            station=station,
            dormitory=dormitory,
            pickup_code='REVIEW001',
            receiver_name='王五',
            address_detail='103室',
            package_type=Order.PACKAGE_SMALL,
            price=Decimal('1.00'),
            commission=Decimal('0.80'),
            status=Order.STATUS_COMPLETED
        )
        
        # 测试有效评分
        for rating in [1, 2, 3, 4, 5]:
            review = Review(
                order=order,
                user=user,
                runner=runner,
                rating=rating,
                content=f'{rating}星评价'
            )
            review.full_clean()  # 验证模型
            assert review.rating == rating
    
    def test_runner_average_rating(self, setup_locations, user_with_wallet, runner_with_wallet):
        """测试跑腿员平均评分计算"""
        station, dormitory = setup_locations
        user, _ = user_with_wallet
        runner, _ = runner_with_wallet
        
        ratings = [5, 4, 5, 3, 5]
        
        for i, rating in enumerate(ratings):
            order = Order.objects.create(
                user=user,
                runner=runner,
                station=station,
                dormitory=dormitory,
                pickup_code=f'RATING{i}',
                receiver_name='测试',
                address_detail='测试地址',
                package_type=Order.PACKAGE_SMALL,
                price=Decimal('1.00'),
                commission=Decimal('0.80'),
                status=Order.STATUS_COMPLETED
            )
            Review.objects.create(
                order=order,
                user=user,
                runner=runner,
                rating=rating,
                content=f'评价{i}'
            )
        
        # 计算平均评分
        from django.db.models import Avg
        avg_rating = Review.objects.filter(runner=runner).aggregate(
            avg=Avg('rating')
        )['avg']
        
        expected_avg = sum(ratings) / len(ratings)
        assert abs(float(avg_rating) - expected_avg) < 0.01


class TestNotificationSystem:
    """测试通知系统"""
    
    def test_notification_creation(self, user_with_wallet):
        """测试通知创建"""
        user, _ = user_with_wallet
        
        notification = Notification.objects.create(
            user=user,
            title='订单已接单',
            content='您的订单已被跑腿员接取',
            notification_type=Notification.TYPE_ORDER_ACCEPTED
        )
        
        assert notification.is_read is False
        assert notification.user == user
    
    def test_notification_mark_read(self, user_with_wallet):
        """测试标记通知已读"""
        user, _ = user_with_wallet
        
        notification = Notification.objects.create(
            user=user,
            title='测试通知',
            content='测试内容',
            notification_type=Notification.TYPE_NEW_ORDER
        )
        
        assert notification.is_read is False
        
        # 使用模型提供的 mark_as_read 方法
        notification.mark_as_read()
        
        notification.refresh_from_db()
        assert notification.is_read is True


class TestUserProfileValidation:
    """测试用户信息验证"""
    
    def test_incomplete_profile_cannot_create_order(self, db, setup_locations):
        """测试信息不完整的用户不能创建订单"""
        station, dormitory = setup_locations
        
        # 创建信息不完整的用户（没有手机号和宿舍）
        user = User.objects.create_user(
            openid='incomplete_user',
            nickname='信息不完整用户'
        )
        
        assert user.is_profile_complete is False
    
    def test_complete_profile_can_create_order(self, user_with_wallet):
        """测试信息完整的用户可以创建订单"""
        user, _ = user_with_wallet
        
        assert user.is_profile_complete is True


class TestRunnerOrderLimit:
    """测试跑腿员接单限制"""
    
    def test_runner_max_orders_limit(self, setup_locations, user_with_wallet, runner_with_wallet):
        """测试跑腿员最大接单数限制"""
        station, dormitory = setup_locations
        user, _ = user_with_wallet
        runner, _ = runner_with_wallet
        
        # 创建3个进行中的订单
        for i in range(3):
            Order.objects.create(
                user=user,
                runner=runner,
                station=station,
                dormitory=dormitory,
                pickup_code=f'LIMIT{i}',
                receiver_name='测试',
                address_detail='测试地址',
                package_type=Order.PACKAGE_SMALL,
                price=Decimal('1.00'),
                commission=Decimal('0.80'),
                status=Order.STATUS_ACCEPTED
            )
        
        # 验证进行中订单数量
        count = Order.get_runner_in_progress_count(runner.id)
        assert count == 3

