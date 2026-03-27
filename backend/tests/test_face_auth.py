"""
人脸识别功能测试脚本
测试 face_recognition 库是否正常工作
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()


def test_face_recognition_import():
    """测试 face_recognition 库导入"""
    print("=" * 50)
    print("测试 1: 检查 face_recognition 库导入")
    print("=" * 50)
    
    try:
        import face_recognition
        import numpy as np
        print(f"✅ face_recognition 版本: {face_recognition.__version__ if hasattr(face_recognition, '__version__') else '已安装'}")
        print(f"✅ numpy 版本: {np.__version__}")
        return True
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False


def test_face_auth_service():
    """测试人脸认证服务"""
    print("\n" + "=" * 50)
    print("测试 2: 检查 FaceAuthService 服务")
    print("=" * 50)
    
    try:
        from apps.face_auth.services import face_auth_service, _ensure_dependencies
        
        # 测试依赖加载
        fr, np = _ensure_dependencies()
        print("✅ FaceAuthService 依赖加载成功")
        print(f"   - tolerance (匹配阈值): {face_auth_service.tolerance}")
        return True
    except Exception as e:
        print(f"❌ 服务初始化失败: {e}")
        return False


def test_face_detection_with_sample():
    """使用示例图片测试人脸检测（如果有的话）"""
    print("\n" + "=" * 50)
    print("测试 3: 人脸检测功能")
    print("=" * 50)
    
    try:
        import face_recognition
        import numpy as np
        
        # 创建一个简单的测试：生成随机图像数据
        # 注意：这不会检测到人脸，只是验证函数可以调用
        print("创建测试图像数据...")
        test_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        
        # 测试人脸检测函数是否可调用
        face_locations = face_recognition.face_locations(test_image)
        print(f"✅ face_locations 函数可正常调用")
        print(f"   - 检测到的人脸数量: {len(face_locations)} (随机图像预期为 0)")
        
        # 测试人脸编码函数
        face_encodings = face_recognition.face_encodings(test_image)
        print(f"✅ face_encodings 函数可正常调用")
        
        return True
    except Exception as e:
        print(f"❌ 人脸检测测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_endpoints():
    """测试 API 端点是否正确注册"""
    print("\n" + "=" * 50)
    print("测试 4: API 端点注册检查")
    print("=" * 50)
    
    try:
        from django.urls import reverse, get_resolver
        
        # 检查 URL 是否注册
        resolver = get_resolver()
        url_names = [pattern.name for pattern in resolver.url_patterns if hasattr(pattern, 'name')]
        
        # 检查 face-auth 相关的 URL
        from apps.face_auth.urls import urlpatterns
        
        print("✅ face_auth URL 配置:")
        for pattern in urlpatterns:
            print(f"   - {pattern.name}: /api/face-auth/{pattern.pattern}")
        
        return True
    except Exception as e:
        print(f"❌ API 端点检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_model():
    """测试数据库模型"""
    print("\n" + "=" * 50)
    print("测试 5: 数据库模型检查")
    print("=" * 50)
    
    try:
        from apps.face_auth.models import FaceFeature
        from django.db import connection
        
        # 检查表是否存在
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES LIKE 'face_features'")
            result = cursor.fetchone()
            
        if result:
            print("✅ face_features 表已创建")
            
            # 查询当前记录数
            count = FaceFeature.objects.count()
            print(f"   - 当前记录数: {count}")
        else:
            print("❌ face_features 表不存在，请运行迁移")
            return False
            
        return True
    except Exception as e:
        print(f"❌ 模型检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("   人脸识别功能测试")
    print("=" * 60)
    
    results = []
    
    # 运行测试
    results.append(("face_recognition 导入", test_face_recognition_import()))
    results.append(("FaceAuthService 服务", test_face_auth_service()))
    results.append(("人脸检测功能", test_face_detection_with_sample()))
    results.append(("API 端点注册", test_api_endpoints()))
    results.append(("数据库模型", test_model()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("   测试结果汇总")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {status} - {name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "-" * 60)
    print(f"  总计: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    if failed == 0:
        print("\n🎉 所有测试通过！人脸识别功能已就绪。")
    else:
        print("\n⚠️ 部分测试失败，请检查上述错误信息。")
    
    return failed == 0


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
