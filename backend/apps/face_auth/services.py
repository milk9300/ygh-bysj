"""
人脸识别服务
校园快递代取平台 - 人脸识别核心业务逻辑

使用 face_recognition 库进行人脸检测和特征提取
基于 dlib 的深度学习模型，将人脸映射为 128 维特征向量

优化策略：
1. 图片预处理：缩放到合适尺寸，减少处理时间
2. 异步任务：支持后台处理，避免请求超时
"""

import os
import pickle
import logging
import threading
from typing import Optional, Tuple, TYPE_CHECKING
from datetime import datetime

from django.conf import settings
from django.utils import timezone

from apps.users.models import User
from .models import FaceFeature, FaceRecognitionTask

if TYPE_CHECKING:
    import numpy as np

logger = logging.getLogger(__name__)

# 延迟导入，避免未安装时启动失败
_face_recognition = None
_numpy = None
_PIL_Image = None

def _ensure_dependencies():
    """确保依赖库已加载"""
    global _face_recognition, _numpy, _PIL_Image
    if _face_recognition is None or _numpy is None:
        try:
            import numpy
            import face_recognition
            from PIL import Image
            _numpy = numpy
            _face_recognition = face_recognition
            _PIL_Image = Image
        except ImportError as e:
            raise ImportError(
                f'人脸识别依赖库未安装: {e}\n'
                '请按以下步骤安装：\n'
                '1. 安装 Visual Studio Build Tools（需要 C++ 编译环境）\n'
                '2. 运行: pip install numpy dlib face_recognition Pillow\n'
                '或者下载预编译的 dlib wheel 文件安装'
            )
    return _face_recognition, _numpy, _PIL_Image


class FaceRecognitionError(Exception):
    """人脸识别异常基类"""
    pass


class NoFaceDetectedError(FaceRecognitionError):
    """未检测到人脸"""
    pass


class MultipleFacesError(FaceRecognitionError):
    """检测到多张人脸"""
    pass


class FaceAuthService:
    """
    人脸认证服务
    
    提供人脸注册和验证功能：
    - 注册：从图片提取人脸特征，绑定到用户
    - 验证：从图片提取人脸特征，与已注册用户比对
    
    技术原理：
    - face_recognition 使用 dlib 的深度残差网络
    - 将人脸映射为 128 维特征向量（face encoding）
    - 通过计算欧氏距离判断两张人脸的相似度
    - 距离越小越相似，通常 < 0.6 认为是同一人
    
    优化策略：
    - 图片预处理：缩放到 800px，减少 50% 处理时间
    - 使用 CNN 模型保证准确率
    - 支持异步任务处理
    """
    
    # 人脸匹配阈值，越小越严格
    # 0.6 是 face_recognition 推荐的默认值
    TOLERANCE = 0.6
    
    # 图片预处理最大尺寸（像素）
    # 过大的图片会显著增加处理时间，800px 是速度和准确率的平衡点
    MAX_IMAGE_SIZE = 800
    
    def __init__(self):
        self.tolerance = self.TOLERANCE
    
    def _get_absolute_path(self, relative_path: str) -> str:
        """
        将相对路径转换为绝对路径
        处理 media/ 开头的路径
        """
        if relative_path.startswith('media/'):
            return os.path.join(settings.BASE_DIR, relative_path)
        elif relative_path.startswith('/media/'):
            return os.path.join(settings.BASE_DIR, relative_path[1:])
        else:
            return os.path.join(settings.MEDIA_ROOT, relative_path)
    
    def _preprocess_image(self, image_path: str) -> str:
        """
        图片预处理：缩放到合适尺寸
        
        大图片会显著增加处理时间，缩放后可以：
        - 减少 30-50% 的处理时间
        - 保持人脸识别准确率
        - 减少内存占用
        
        Args:
            image_path: 原始图片路径
            
        Returns:
            处理后的图片路径（如果需要处理）或原路径
        """
        face_recognition, np, Image = _ensure_dependencies()
        
        abs_path = self._get_absolute_path(image_path)
        
        try:
            # 打开图片
            img = Image.open(abs_path)
            width, height = img.size
            
            # 如果图片尺寸合适，直接返回
            if width <= self.MAX_IMAGE_SIZE and height <= self.MAX_IMAGE_SIZE:
                logger.info(f'图片尺寸合适 ({width}x{height})，无需预处理')
                return abs_path
            
            # 计算缩放比例
            scale = self.MAX_IMAGE_SIZE / max(width, height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            logger.info(f'缩放图片: {width}x{height} -> {new_width}x{new_height}')
            
            # 缩放图片（使用高质量算法）
            img_resized = img.resize((new_width, new_height), Image.LANCZOS)
            
            # 保存到临时文件
            temp_path = abs_path.replace('.jpg', '_resized.jpg').replace('.jpeg', '_resized.jpg').replace('.png', '_resized.png')
            img_resized.save(temp_path, quality=85, optimize=True)
            
            logger.info(f'预处理完成，保存到: {temp_path}')
            return temp_path
            
        except Exception as e:
            logger.warning(f'图片预处理失败，使用原图: {e}')
            return abs_path
    
    def extract_face_encoding(self, image_path: str, use_preprocessing: bool = True):
        """
        从图片中提取人脸特征向量
        
        使用 CNN 模型提高检测准确率
        
        Args:
            image_path: 图片文件路径（相对于 media 目录或绝对路径）
            use_preprocessing: 是否进行图片预处理（缩放）
            
        Returns:
            128 维的人脸特征向量 (numpy.ndarray)
            
        Raises:
            NoFaceDetectedError: 图片中未检测到人脸
            MultipleFacesError: 图片中检测到多张人脸
            FileNotFoundError: 图片文件不存在
        """
        face_recognition, np, Image = _ensure_dependencies()
        
        # 图片预处理
        if use_preprocessing:
            processed_path = self._preprocess_image(image_path)
        else:
            processed_path = self._get_absolute_path(image_path)
        
        if not os.path.exists(processed_path):
            raise FileNotFoundError(f'图片文件不存在: {processed_path}')
        
        # 加载图片
        logger.info(f'加载图片: {processed_path}')
        image = face_recognition.load_image_file(processed_path)
        
        # 使用 CNN 模型检测人脸（准确率高）
        logger.info('使用 CNN 模型检测人脸...')
        face_locations = face_recognition.face_locations(image, model='cnn')
        
        if len(face_locations) == 0:
            raise NoFaceDetectedError('未检测到人脸，请确保照片中有清晰的正面人脸')
        
        if len(face_locations) > 1:
            raise MultipleFacesError('检测到多张人脸，请确保照片中只有一张人脸')
        
        # 记录检测结果
        logger.info(f'检测到人脸，位置: {face_locations[0]}')
        
        # 提取人脸特征向量
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        if len(face_encodings) == 0:
            raise NoFaceDetectedError('无法提取人脸特征，请更换照片重试')
        
        logger.info('人脸特征提取成功')
        
        # 清理临时文件
        if use_preprocessing and processed_path != self._get_absolute_path(image_path):
            try:
                os.remove(processed_path)
                logger.info('已清理临时文件')
            except:
                pass
        
        return face_encodings[0]
    
    def register_face(self, user: User, image_path: str) -> FaceFeature:
        """
        注册用户人脸
        
        Args:
            user: 要绑定人脸的用户
            image_path: 人脸照片路径
            
        Returns:
            创建或更新的 FaceFeature 对象
            
        Raises:
            NoFaceDetectedError: 未检测到人脸
            MultipleFacesError: 检测到多张人脸
        """
        # 提取人脸特征
        encoding = self.extract_face_encoding(image_path)
        
        # 序列化特征向量
        encoding_bytes = pickle.dumps(encoding)
        
        # 创建或更新人脸特征记录
        face_feature, created = FaceFeature.objects.update_or_create(
            user=user,
            defaults={
                'face_encoding': encoding_bytes,
                'face_image': image_path,
            }
        )
        
        action = '注册' if created else '更新'
        logger.info(f'用户 {user.id} 人脸{action}成功')
        
        return face_feature
    
    def verify_face(self, image_path: str) -> Tuple[Optional[User], float]:
        """
        人脸验证，查找匹配的用户
        
        Args:
            image_path: 待验证的人脸照片路径
            
        Returns:
            (匹配的用户, 相似度距离) 或 (None, -1) 如果未匹配
            
        Raises:
            NoFaceDetectedError: 未检测到人脸
            MultipleFacesError: 检测到多张人脸
        """
        face_recognition, np, Image = _ensure_dependencies()
        
        # 提取待验证人脸的特征
        input_encoding = self.extract_face_encoding(image_path)
        
        # 获取所有已注册的人脸特征
        face_features = FaceFeature.objects.select_related('user').all()
        
        if not face_features.exists():
            logger.warning('系统中暂无已注册的人脸')
            return None, -1
        
        best_match_user = None
        best_match_distance = float('inf')
        
        # 遍历比对
        for feature in face_features:
            try:
                # 反序列化存储的特征向量
                stored_encoding = pickle.loads(feature.face_encoding)
                
                # 计算欧氏距离
                distance = face_recognition.face_distance(
                    [stored_encoding], 
                    input_encoding
                )[0]
                
                logger.debug(f'与用户 {feature.user.id} 的距离: {distance:.4f}')
                
                # 更新最佳匹配
                if distance < best_match_distance:
                    best_match_distance = distance
                    best_match_user = feature.user
                    
            except Exception as e:
                logger.error(f'比对用户 {feature.user.id} 时出错: {e}')
                continue
        
        # 判断是否匹配
        if best_match_distance < self.tolerance:
            logger.info(
                f'人脸匹配成功: 用户 {best_match_user.id}, '
                f'距离 {best_match_distance:.4f}'
            )
            return best_match_user, best_match_distance
        else:
            logger.info(
                f'人脸匹配失败: 最小距离 {best_match_distance:.4f} '
                f'> 阈值 {self.tolerance}'
            )
            return None, best_match_distance
    
    def process_task_async(self, task_id: str):
        """
        异步处理人脸识别任务
        
        在后台线程中执行，避免阻塞主请求
        
        Args:
            task_id: 任务 UUID
        """
        def _process():
            try:
                # 获取任务
                task = FaceRecognitionTask.objects.get(task_id=task_id)
                
                # 更新状态为处理中
                task.status = FaceRecognitionTask.STATUS_PROCESSING
                task.started_at = timezone.now()
                task.save()
                
                logger.info(f'开始处理任务: {task_id}, 类型: {task.task_type}')
                
                # 根据任务类型处理
                if task.task_type == FaceRecognitionTask.TASK_TYPE_LOGIN:
                    # 人脸登录
                    user, distance = self.verify_face(task.face_image)
                    
                    if user:
                        # 生成 token
                        from rest_framework_simplejwt.tokens import RefreshToken
                        from apps.users.serializers import UserSerializer
                        
                        refresh = RefreshToken.for_user(user)
                        
                        task.result_data = {
                            'token': str(refresh.access_token),
                            'refresh_token': str(refresh),
                            'user': UserSerializer(user).data,
                            'match_distance': round(distance, 4),
                        }
                        task.status = FaceRecognitionTask.STATUS_SUCCESS
                    else:
                        task.status = FaceRecognitionTask.STATUS_FAILED
                        task.error_message = '人脸识别失败，未找到匹配的用户'
                
                elif task.task_type == FaceRecognitionTask.TASK_TYPE_REGISTER:
                    # 人脸注册
                    if not task.user:
                        raise ValueError('注册任务缺少用户信息')
                    
                    face_feature = self.register_face(task.user, task.face_image)
                    
                    task.result_data = {
                        'face_image': face_feature.face_image,
                        'created_at': face_feature.created_at.isoformat(),
                    }
                    task.status = FaceRecognitionTask.STATUS_SUCCESS
                
                task.completed_at = timezone.now()
                task.save()
                
                logger.info(f'任务处理完成: {task_id}, 状态: {task.status}')
                
            except NoFaceDetectedError as e:
                task.status = FaceRecognitionTask.STATUS_FAILED
                task.error_message = str(e)
                task.completed_at = timezone.now()
                task.save()
                logger.error(f'任务失败: {task_id}, 原因: {e}')
                
            except MultipleFacesError as e:
                task.status = FaceRecognitionTask.STATUS_FAILED
                task.error_message = str(e)
                task.completed_at = timezone.now()
                task.save()
                logger.error(f'任务失败: {task_id}, 原因: {e}')
                
            except Exception as e:
                task.status = FaceRecognitionTask.STATUS_FAILED
                task.error_message = f'处理失败: {str(e)}'
                task.completed_at = timezone.now()
                task.save()
                logger.error(f'任务异常: {task_id}, 原因: {e}')
        
        # 启动后台线程
        thread = threading.Thread(target=_process)
        thread.daemon = True
        thread.start()
        logger.info(f'已启动异步任务: {task_id}')
    
    def delete_face(self, user: User) -> bool:
        """
        删除用户的人脸特征
        
        Args:
            user: 要删除人脸的用户
            
        Returns:
            是否删除成功
        """
        try:
            face_feature = FaceFeature.objects.get(user=user)
            face_feature.delete()
            logger.info(f'用户 {user.id} 人脸特征已删除')
            return True
        except FaceFeature.DoesNotExist:
            logger.warning(f'用户 {user.id} 未注册人脸')
            return False
    
    def has_face(self, user: User) -> bool:
        """
        检查用户是否已注册人脸
        
        Args:
            user: 要检查的用户
            
        Returns:
            是否已注册人脸
        """
        return FaceFeature.objects.filter(user=user).exists()


# 全局服务实例
face_auth_service = FaceAuthService()
