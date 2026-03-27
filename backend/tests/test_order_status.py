"""
订单状态流转测试
测试接单、取件、送达、完成、取消等状态流转功能
"""

import pytest
from decimal import Decimal
from django.utils import timezone

from apps.users.models import User
from apps.orders.models import Order
from apps.locations.models import ExpressStation, Dormitory
from apps.wallet.models import Wallet


@pytest.fixture
def station(db):
    """创建快递站"""
    return ExpressStation.objects.create(
        name='测试快递站',
        address='测试地址',
        is_active=True
    )


@pytest.fixture
def dormitory(db):
    """创建宿舍楼"""
    return Dormitory.objects.create(
        name='测试宿舍楼',
        area='A区',
        is_active=True
    )


@pytest.fixture
def user(db, dormitory):
    """创建普通用户"""
    user = User.objects.create_user(
        openid='test_user_openid',
        nickname='测试用户',
        phone='13800138000',
        dormitory=dormitory,
        room_number='101'
    )
    # 创建钱包并充值
    wallet = Wallet.objects.create(user=user, balance=Decimal('100.00'))
    return user


@pytest.fixture
def runner(db, dormitory):
    """创建跑腿员"""
    runner = User.objects.create_user(
        openid='test_runner_openid',
        nickname='测试跑腿员',
        phone='13900139000',
        role=1,  # 跑腿员角色
        dormitory=dormitory,
        room_number='201'
    )
    # 创建钱包
    Wallet.objects.create(user=runner, balance=Decimal('0.00'))
    return runner


@pytest.fixture
def pending_order(db, user, station, dormitory):
    """创建待接单订单"""
    return Order.objects.create(
        user=user,
        station=station,
        dormitory=dormitory,
        pickup_code='ABC123',
        receiver_name='张三',
        address_detail='101室',
        package_type=Order.PACKAGE_SMALL,
        price=Decimal('1.00'),
        commission=Decimal('0.80'),
        status=Order.STATUS_PENDING
    )


class TestOrderAccept:
    """测试接单功能"""
    
    def test_runner_accept_order_success(self, pending_order, runner):
        """跑腿员成功接单"""
        order = pending_order
        
        # 模拟接单操作
        order.status = Order.STATUS_ACCEPTED
        order.runner = runner
        order.accepted_at = timezone.now()
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_ACCEPTED
        assert order.runner == runner
        assert order.accepted_at is not None
    
    def test_runner_in_progress_count(self, runner, station, dormitory, user):
        """测试跑腿员进行中订单计数"""
        # 创建3个进行中的订单
        for i in range(3):
            Order.objects.create(
                user=user,
                runner=runner,
                station=station,
                dormitory=dormitory,
                pickup_code=f'CODE{i}',
                receiver_name='测试',
                address_detail='测试地址',
                package_type=Order.PACKAGE_SMALL,
                price=Decimal('1.00'),
                commission=Decimal('0.80'),
                status=Order.STATUS_ACCEPTED
            )
        
        count = Order.get_runner_in_progress_count(runner.id)
        assert count == 3


class TestOrderStatusTransition:
    """测试订单状态流转"""
    
    def test_pickup_status_update(self, pending_order, runner):
        """测试取件状态更新"""
        order = pending_order
        order.status = Order.STATUS_ACCEPTED
        order.runner = runner
        order.accepted_at = timezone.now()
        order.save()
        
        # 更新为已取件
        order.status = Order.STATUS_PICKED
        order.picked_at = timezone.now()
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_PICKED
        assert order.picked_at is not None
    
    def test_deliver_status_update(self, pending_order, runner):
        """测试送达状态更新"""
        order = pending_order
        order.status = Order.STATUS_PICKED
        order.runner = runner
        order.save()
        
        # 更新为已送达
        order.status = Order.STATUS_DELIVERED
        order.delivered_at = timezone.now()
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_DELIVERED
        assert order.delivered_at is not None
    
    def test_complete_order_with_commission(self, pending_order, runner, user):
        """测试完成订单并结算佣金"""
        order = pending_order
        order.status = Order.STATUS_DELIVERED
        order.runner = runner
        order.save()
        
        runner_wallet = Wallet.objects.get(user=runner)
        initial_balance = runner_wallet.balance
        
        # 完成订单
        order.status = Order.STATUS_COMPLETED
        order.completed_at = timezone.now()
        order.save()
        
        # 结算佣金
        runner_wallet.receive_income(
            amount=order.commission,
            order_id=order.id,
            description=f'订单#{order.id}佣金'
        )
        
        runner_wallet.refresh_from_db()
        assert runner_wallet.balance == initial_balance + order.commission
        assert order.status == Order.STATUS_COMPLETED


class TestOrderCancel:
    """测试订单取消功能"""
    
    def test_cancel_pending_order_with_refund(self, pending_order, user):
        """测试取消待接单订单并退款"""
        order = pending_order
        user_wallet = Wallet.objects.get(user=user)
        initial_balance = user_wallet.balance
        
        # 取消订单
        order.status = Order.STATUS_CANCELLED
        order.cancelled_at = timezone.now()
        order.save()
        
        # 退款
        user_wallet.refund(
            amount=order.price,
            order_id=order.id,
            description=f'订单#{order.id}取消退款'
        )
        
        order.refresh_from_db()
        user_wallet.refresh_from_db()
        
        assert order.status == Order.STATUS_CANCELLED
        assert user_wallet.balance == initial_balance + order.price
    
    def test_request_cancel_accepted_order(self, pending_order, runner):
        """测试申请取消已接单订单"""
        order = pending_order
        order.status = Order.STATUS_ACCEPTED
        order.runner = runner
        order.save()
        
        # 申请取消
        order.status = Order.STATUS_CANCEL_PENDING
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_CANCEL_PENDING
    
    def test_approve_cancel_request(self, pending_order, runner, user):
        """测试跑腿员同意取消"""
        order = pending_order
        order.status = Order.STATUS_CANCEL_PENDING
        order.runner = runner
        order.save()
        
        user_wallet = Wallet.objects.get(user=user)
        initial_balance = user_wallet.balance
        
        # 同意取消
        order.status = Order.STATUS_CANCELLED
        order.cancelled_at = timezone.now()
        order.runner = None
        order.save()
        
        # 退款
        user_wallet.refund(
            amount=order.price,
            order_id=order.id,
            description=f'订单#{order.id}取消退款'
        )
        
        order.refresh_from_db()
        user_wallet.refresh_from_db()
        
        assert order.status == Order.STATUS_CANCELLED
        assert order.runner is None
        assert user_wallet.balance == initial_balance + order.price
    
    def test_reject_cancel_request(self, pending_order, runner):
        """测试跑腿员拒绝取消"""
        order = pending_order
        order.status = Order.STATUS_CANCEL_PENDING
        order.runner = runner
        order.save()
        
        # 拒绝取消，恢复为已接单
        order.status = Order.STATUS_ACCEPTED
        order.save()
        
        order.refresh_from_db()
        assert order.status == Order.STATUS_ACCEPTED
        assert order.runner == runner


class TestOrderStatusValidation:
    """测试订单状态验证"""
    
    def test_order_can_cancel_property(self, pending_order):
        """测试订单是否可取消属性"""
        order = pending_order
        
        # 待接单状态可取消
        assert order.can_cancel is True
        
        # 已接单状态可取消
        order.status = Order.STATUS_ACCEPTED
        assert order.can_cancel is True
        
        # 已取件状态不可取消
        order.status = Order.STATUS_PICKED
        assert order.can_cancel is False
        
        # 已送达状态不可取消
        order.status = Order.STATUS_DELIVERED
        assert order.can_cancel is False
    
    def test_order_is_in_progress_property(self, pending_order, runner):
        """测试订单是否进行中属性"""
        order = pending_order
        order.runner = runner
        
        # 待接单不是进行中
        assert order.is_in_progress is False
        
        # 已接单是进行中
        order.status = Order.STATUS_ACCEPTED
        assert order.is_in_progress is True
        
        # 已取件是进行中
        order.status = Order.STATUS_PICKED
        assert order.is_in_progress is True
        
        # 已送达是进行中
        order.status = Order.STATUS_DELIVERED
        assert order.is_in_progress is True
        
        # 已完成不是进行中
        order.status = Order.STATUS_COMPLETED
        assert order.is_in_progress is False
