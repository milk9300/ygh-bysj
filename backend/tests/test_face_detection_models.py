"""
测试人脸检测模型（CNN vs HOG）
用于验证 CNN 模型和 HOG 回退机制
"""

import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.face_auth.services import face_auth_service, NoFaceDetectedError, MultipleFacesError


def test_face_detection():
    """测试人脸检测"""
    
    print("=" * 60)
    print("人脸检测模型测试（CNN + HOG 回退）")
    print("=" * 60)
    
    # 提示用户输入图片路径
    print("\n请输入要测试的图片路径（相对于 media 目录）：")
    print("例如：face_images/test_face.jpg")
    image_path = input("> ").strip()
    
    if not image_path:
        print("❌ 未输入图片路径")
        return
    
    try:
        print(f"\n开始检测人脸...")
        print(f"图片路径: {image_path}")
        print("-" * 60)
        
        # 提取人脸特征（会自动使用 CNN + HOG 回退）
        encoding = face_auth_service.extract_face_encoding(image_path)
        
        print("-" * 60)
        print(f"✅ 人脸检测成功！")
        print(f"特征向量维度: {len(encoding)}")
        print(f"特征向量前 10 维: {encoding[:10]}")
        
    except NoFaceDetectedError as e:
        print("-" * 60)
        print(f"❌ 未检测到人脸: {e}")
        print("\n可能的原因：")
        print("1. 照片中没有人脸")
        print("2. 人脸角度过大（侧脸、低头等）")
        print("3. 光线太暗或过曝")
        print("4. 人脸被遮挡（口罩、手等）")
        print("5. 图片分辨率过低")
        
    except MultipleFacesError as e:
        print("-" * 60)
        print(f"❌ 检测到多张人脸: {e}")
        print("请确保照片中只有一张人脸")
        
    except FileNotFoundError as e:
        print("-" * 60)
        print(f"❌ 文件不存在: {e}")
        
    except Exception as e:
        print("-" * 60)
        print(f"❌ 发生错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    test_face_detection()
