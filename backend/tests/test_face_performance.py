"""
人脸识别性能测试
测试 HOG vs CNN 模型的处理速度
"""

import os
import sys
import time
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from apps.face_auth.services import face_auth_service

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


def test_face_detection_speed():
    """测试人脸检测速度"""
    print("\n" + "=" * 60)
    print("   人脸识别性能测试")
    print("=" * 60)
    
    # 查找测试图片
    test_images = []
    media_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'media')
    face_login_dir = os.path.join(media_root, 'uploads', 'face_login')
    
    if os.path.exists(face_login_dir):
        for filename in os.listdir(face_login_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                test_images.append(os.path.join(face_login_dir, filename))
    
    if not test_images:
        print("❌ 未找到测试图片")
        print(f"   请在以下目录上传人脸照片: {face_login_dir}")
        return False
    
    print(f"\n找到 {len(test_images)} 张测试图片")
    
    # 测试第一张图片
    test_image = test_images[0]
    print(f"\n测试图片: {os.path.basename(test_image)}")
    print("-" * 60)
    
    try:
        # 测试处理速度
        start_time = time.time()
        encoding = face_auth_service.extract_face_encoding(test_image)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        print(f"\n✅ 人脸识别成功")
        print(f"   处理时间: {processing_time:.2f} 秒")
        print(f"   特征向量维度: {len(encoding)}")
        
        # 判断性能
        if processing_time < 5:
            print(f"   性能评级: ⭐⭐⭐ 优秀（< 5秒）")
        elif processing_time < 10:
            print(f"   性能评级: ⭐⭐ 良好（5-10秒）")
        elif processing_time < 30:
            print(f"   性能评级: ⭐ 可接受（10-30秒）")
        else:
            print(f"   性能评级: ⚠️ 较慢（> 30秒）")
            print(f"   建议: 考虑使用 GPU 加速或优化图片大小")
        
        return True
        
    except Exception as e:
        print(f"\n❌ 人脸识别失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行性能测试"""
    try:
        success = test_face_detection_speed()
        
        print("\n" + "=" * 60)
        if success:
            print("   测试完成")
        else:
            print("   测试失败")
        print("=" * 60 + "\n")
        
        return success
        
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
