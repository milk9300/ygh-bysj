"""
评价视图
校园快递代取平台 - 评价模块
"""

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination

from .models import Review
from .serializers import (
    ReviewCreateSerializer,
    ReviewSerializer,
    RunnerReviewListSerializer,
    RunnerRatingSerializer
)
from apps.users.models import User
from utils.response import success_response, error_response, ErrorCode


class ReviewPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


class ReviewCreateView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ReviewCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if not serializer.is_valid():
            first_error = next(iter(serializer.errors.values()))[0]
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=str(first_error),
                data=serializer.errors
            )
        
        review = serializer.save()
        return success_response(
            data=ReviewSerializer(review).data,
            message='评价成功'
        )


class RunnerReviewListView(APIView):
    permission_classes = [IsAuthenticated]
    pagination_class = ReviewPagination
    
    def get(self, request, runner_id):
        try:
            runner = User.objects.get(id=runner_id)
        except User.DoesNotExist:
            return error_response(code=ErrorCode.PARAM_ERROR, message='跑腿员不存在')
        
        if runner.role != 1:
            return error_response(code=ErrorCode.PARAM_ERROR, message='该用户不是跑腿员')
        
        reviews = Review.objects.filter(runner_id=runner_id).select_related('user')
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(reviews, request)
        
        average_rating = Review.get_runner_average_rating(runner_id)
        review_count = Review.get_runner_review_count(runner_id)
        serializer = RunnerReviewListSerializer(page, many=True)
        
        return success_response(
            data={
                'runner_id': runner_id,
                'runner_nickname': runner.nickname,
                'average_rating': average_rating,
                'review_count': review_count,
                'reviews': serializer.data,
                'page': paginator.page.number if paginator.page else 1,
                'page_size': paginator.page_size,
                'total_pages': paginator.page.paginator.num_pages if paginator.page else 1,
                'total_count': paginator.page.paginator.count if paginator.page else 0
            },
            message='获取成功'
        )


class RunnerRatingView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, runner_id):
        try:
            runner = User.objects.get(id=runner_id)
        except User.DoesNotExist:
            return error_response(code=ErrorCode.PARAM_ERROR, message='跑腿员不存在')
        
        average_rating = Review.get_runner_average_rating(runner_id)
        review_count = Review.get_runner_review_count(runner_id)
        
        return success_response(
            data={
                'runner_id': runner_id,
                'runner_nickname': runner.nickname,
                'average_rating': average_rating,
                'review_count': review_count
            },
            message='获取成功'
        )


class MyReviewsView(APIView):
    permission_classes = [IsAuthenticated]
    pagination_class = ReviewPagination
    
    def get(self, request):
        reviews = Review.objects.filter(user=request.user).select_related('order', 'runner')
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(reviews, request)
        serializer = ReviewSerializer(page, many=True)
        
        return success_response(
            data={
                'reviews': serializer.data,
                'page': paginator.page.number if paginator.page else 1,
                'page_size': paginator.page_size,
                'total_pages': paginator.page.paginator.num_pages if paginator.page else 1,
                'total_count': paginator.page.paginator.count if paginator.page else 0
            },
            message='获取成功'
        )
