"""
通知服务工具函数
校园快递代取平台 - 通知模块

提供创建各类通知的便捷函数，在订单状态变更、跑腿员申请审核等场景触发通知。

Requirements: 10.1, 10.2, 10.3, 10.4, 10.5
"""

from apps.notifications.models import Notification
from apps.users.models import User


def create_notification(user, title, content, notification_type, order=None):
    """
    创建通知的基础函数
    
    Args:
        user: 接收通知的用户
        title: 通知标题
        content: 通知内容
        notification_type: 通知类型
        order: 关联订单（可选）
    
    Returns:
        Notification: 创建的通知对象
    """
    return Notification.objects.create(
        user=user,
        title=title,
        content=content,
        notification_type=notification_type,
        order=order
    )


def notify_order_accepted(order):
    """
    通知用户订单已被接单
    
    当跑腿员接取订单后，通知发单用户。
    
    Requirements: 10.1
    
    Args:
        order: 被接取的订单对象
    """
    runner_name = order.runner.nickname or order.runner.real_name or '跑腿员'
    
    return create_notification(
        user=order.user,
        title='订单已被接单',
        content=f'您的订单#{order.id}已被{runner_name}接取，正在为您取件中。',
        notification_type=Notification.TYPE_ORDER_ACCEPTED,
        order=order
    )


def notify_order_picked(order):
    """
    通知用户快递已取件
    
    当跑腿员取件成功后，通知发单用户。
    
    Requirements: 10.2
    
    Args:
        order: 已取件的订单对象
    """
    return create_notification(
        user=order.user,
        title='快递已取出',
        content=f'您的订单#{order.id}快递已取出，跑腿员正在配送中。',
        notification_type=Notification.TYPE_ORDER_PICKED,
        order=order
    )


def notify_order_delivered(order):
    """
    通知用户快递已送达
    
    当跑腿员送达宿舍后，通知发单用户。
    
    Requirements: 10.3
    
    Args:
        order: 已送达的订单对象
    """
    return create_notification(
        user=order.user,
        title='快递已送达',
        content=f'您的订单#{order.id}快递已送达，请及时确认收货。',
        notification_type=Notification.TYPE_ORDER_DELIVERED,
        order=order
    )


def notify_runner_approved(user):
    """
    通知用户跑腿员申请已通过
    
    当管理员审核通过跑腿员申请后，通知申请人。
    
    Requirements: 10.4
    
    Args:
        user: 申请通过的用户
    """
    return create_notification(
        user=user,
        title='跑腿员申请已通过',
        content='恭喜！您的跑腿员申请已通过审核，现在可以开始接单赚取佣金了。',
        notification_type=Notification.TYPE_RUNNER_APPROVED
    )


def notify_runner_rejected(user, reason=''):
    """
    通知用户跑腿员申请被拒绝
    
    当管理员拒绝跑腿员申请后，通知申请人。
    
    Requirements: 10.4
    
    Args:
        user: 申请被拒绝的用户
        reason: 拒绝原因
    """
    content = '很抱歉，您的跑腿员申请未通过审核。'
    if reason:
        content += f'原因：{reason}'
    content += '如有疑问，请联系管理员。'
    
    return create_notification(
        user=user,
        title='跑腿员申请未通过',
        content=content,
        notification_type=Notification.TYPE_RUNNER_REJECTED
    )


def notify_new_order(order):
    """
    通知在线跑腿员有新订单
    
    当有新订单发布时，通知所有跑腿员。
    
    Requirements: 10.5
    
    Args:
        order: 新发布的订单对象
    
    Returns:
        list: 创建的通知对象列表
    """
    # 获取所有跑腿员（排除发单用户自己）
    runners = User.objects.filter(
        role=1,  # 跑腿员角色
        is_active=True
    ).exclude(id=order.user_id)
    
    notifications = []
    station_name = order.station.name if order.station else '未知站点'
    dormitory_name = order.dormitory.name if order.dormitory else '未知宿舍'
    
    for runner in runners:
        notification = create_notification(
            user=runner,
            title='新订单通知',
            content=f'有新订单可接！从{station_name}到{dormitory_name}，佣金{order.commission}元。',
            notification_type=Notification.TYPE_NEW_ORDER,
            order=order
        )
        notifications.append(notification)
    
    return notifications


def notify_order_cancelled(order, notify_user=True, notify_runner=True):
    """
    通知订单已取消
    
    当订单被取消时，通知相关用户。
    
    Args:
        order: 被取消的订单对象
        notify_user: 是否通知发单用户
        notify_runner: 是否通知跑腿员
    
    Returns:
        list: 创建的通知对象列表
    """
    notifications = []
    
    if notify_user:
        notification = create_notification(
            user=order.user,
            title='订单已取消',
            content=f'您的订单#{order.id}已取消，费用已退还至您的钱包。',
            notification_type=Notification.TYPE_ORDER_CANCELLED,
            order=order
        )
        notifications.append(notification)
    
    if notify_runner and order.runner:
        notification = create_notification(
            user=order.runner,
            title='订单已取消',
            content=f'订单#{order.id}已被用户取消。',
            notification_type=Notification.TYPE_ORDER_CANCELLED,
            order=order
        )
        notifications.append(notification)
    
    return notifications


def notify_cancel_request(order):
    """
    通知跑腿员用户申请取消订单
    
    当用户申请取消已接单的订单时，通知跑腿员。
    
    Args:
        order: 申请取消的订单对象
    """
    if not order.runner:
        return None
    
    return create_notification(
        user=order.runner,
        title='用户申请取消订单',
        content=f'用户申请取消订单#{order.id}，请确认是否同意取消。',
        notification_type=Notification.TYPE_CANCEL_REQUEST,
        order=order
    )
