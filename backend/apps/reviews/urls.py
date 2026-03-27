"""
评价模块 URL 配置
校园快递代取平台 - 评价模块
"""

from django.urls import path
from .views import (
    ReviewCreateView,
    RunnerReviewListView,
    RunnerRatingView,
    MyReviewsView
)

urlpatterns = [
    # 提交评价
    path('', ReviewCreateView.as_view(), name='review-create'),
    
    # 我的评价列表
    path('my/', MyReviewsView.as_view(), name='my-reviews'),
    
    # 跑腿员评价列表
    path('runner/<int:runner_id>/', RunnerReviewListView.as_view(), name='runner-reviews'),
    
    # 跑腿员评分统计
    path('runner/<int:runner_id>/rating/', RunnerRatingView.as_view(), name='runner-rating'),
]
