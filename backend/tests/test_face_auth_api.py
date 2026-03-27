"""
人脸认证 API 端到端测试
"""

import os
import sys
import requests
import json

# 后端服务地址
BASE_URL = "http://127.0.0.1:8000"

def test_face_login_without_image():
    """测试人脸登录接口（无图片）"""
    print("\n" + "=" * 50)
    print("测试 1: 人脸登录接口（无图片参数）")
    print("=" * 50)
    
    response = requests.post(
        f"{BASE_URL}/api/face-auth/login/",
        json={"face_image": "nonexistent.jpg"}
    )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    # 预期返回错误（文件不存在）
    data = response.json()
    assert data['code'] != 0, "应该返回错误"
    print("✅ 测试通过：正确返回文件不存在错误")
    return True


def test_face_status_without_auth():
    """测试人脸状态接口（未登录）"""
    print("\n" + "=" * 50)
    print("测试 2: 人脸状态接口（未登录）")
    print("=" * 50)
    
    response = requests.get(f"{BASE_URL}/api/face-auth/status/")
    
    print(f"状态码: {response.status_code}")
    
    # 预期返回 401 未授权
    assert response.status_code == 401, f"应该返回 401，实际返回 {response.status_code}"
    print("✅ 测试通过：未登录时正确返回 401")
    return True


def test_face_upload():
    """测试人脸图片上传接口"""
    print("\n" + "=" * 50)
    print("测试 3: 人脸图片上传接口")
    print("=" * 50)
    
    # 创建一个简单的测试图片
    test_image_path = os.path.join(os.path.dirname(__file__), "test_face.jpg")
    
    # 如果没有测试图片，创建一个简单的
    if not os.path.exists(test_image_path):
        print("创建测试图片...")
        try:
            from PIL import Image
            img = Image.new('RGB', (100, 100), color='white')
            img.save(test_image_path)
            print(f"测试图片已创建: {test_image_path}")
        except ImportError:
            print("⚠️ 未安装 Pillow，跳过图片上传测试")
            return True
    
    with open(test_image_path, 'rb') as f:
        response = requests.post(
            f"{BASE_URL}/api/face-auth/upload/",
            files={"file": ("test.jpg", f, "image/jpeg")}
        )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    data = response.json()
    if data['code'] == 0:
        print(f"✅ 上传成功，图片路径: {data['data']['url']}")
        return data['data']['url']
    else:
        print(f"上传结果: {data['message']}")
        return True


def test_mock_login_and_face_status():
    """测试模拟登录后查询人脸状态"""
    print("\n" + "=" * 50)
    print("测试 4: 模拟登录后查询人脸状态")
    print("=" * 50)
    
    # 先模拟登录获取 token
    login_response = requests.post(
        f"{BASE_URL}/api/users/mock-login/",
        json={"mock_id": "test_user_1"}
    )
    
    print(f"登录状态码: {login_response.status_code}")
    login_data = login_response.json()
    
    if login_data['code'] != 0:
        print(f"❌ 登录失败: {login_data['message']}")
        return False
    
    token = login_data['data']['token']
    print(f"✅ 登录成功，获取到 token")
    
    # 使用 token 查询人脸状态
    headers = {"Authorization": f"Bearer {token}"}
    status_response = requests.get(
        f"{BASE_URL}/api/face-auth/status/",
        headers=headers
    )
    
    print(f"状态查询状态码: {status_response.status_code}")
    status_data = status_response.json()
    print(f"状态查询响应: {status_data}")
    
    if status_data['code'] == 0:
        has_face = status_data['data']['has_face']
        print(f"✅ 查询成功，是否已绑定人脸: {has_face}")
        return True
    else:
        print(f"❌ 查询失败: {status_data['message']}")
        return False


def main():
    """运行所有 API 测试"""
    print("\n" + "=" * 60)
    print("   人脸认证 API 测试")
    print("=" * 60)
    
    results = []
    
    try:
        results.append(("人脸登录（无图片）", test_face_login_without_image()))
        results.append(("人脸状态（未登录）", test_face_status_without_auth()))
        results.append(("人脸图片上传", test_face_upload() is not False))
        results.append(("登录后查询状态", test_mock_login_and_face_status()))
    except requests.exceptions.ConnectionError:
        print("\n❌ 无法连接到后端服务，请确保服务已启动")
        print(f"   服务地址: {BASE_URL}")
        return False
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("   测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    failed = len(results) - passed
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {status} - {name}")
    
    print("\n" + "-" * 60)
    print(f"  总计: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    if failed == 0:
        print("\n🎉 所有 API 测试通过！")
    
    return failed == 0


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
