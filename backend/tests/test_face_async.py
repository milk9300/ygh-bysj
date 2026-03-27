"""
人脸识别异步功能测试
测试异步任务处理和轮询机制
"""

import os
import sys
import time
import requests

# 后端服务地址
BASE_URL = "http://127.0.0.1:8000"


def test_async_face_login():
    """测试异步人脸登录流程"""
    print("\n" + "=" * 60)
    print("   异步人脸登录测试")
    print("=" * 60)
    
    # 查找测试图片
    media_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'media')
    face_login_dir = os.path.join(media_root, 'uploads', 'face_login')
    
    test_images = []
    if os.path.exists(face_login_dir):
        for filename in os.listdir(face_login_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                test_images.append(os.path.join(face_login_dir, filename))
    
    if not test_images:
        print("❌ 未找到测试图片")
        print(f"   请在以下目录上传人脸照片: {face_login_dir}")
        return False
    
    test_image = test_images[0]
    print(f"\n使用测试图片: {os.path.basename(test_image)}")
    
    # 步骤 1: 上传图片
    print("\n步骤 1: 上传人脸图片...")
    with open(test_image, 'rb') as f:
        upload_response = requests.post(
            f"{BASE_URL}/api/face-auth/upload/",
            files={"file": ("test.jpg", f, "image/jpeg")}
        )
    
    if upload_response.status_code != 200:
        print(f"❌ 上传失败: {upload_response.status_code}")
        return False
    
    upload_data = upload_response.json()
    if upload_data['code'] != 0:
        print(f"❌ 上传失败: {upload_data['message']}")
        return False
    
    face_image_url = upload_data['data']['url']
    print(f"✅ 上传成功: {face_image_url}")
    
    # 步骤 2: 提交人脸登录任务
    print("\n步骤 2: 提交人脸登录任务...")
    login_response = requests.post(
        f"{BASE_URL}/api/face-auth/login/",
        json={"face_image": face_image_url}
    )
    
    if login_response.status_code != 200:
        print(f"❌ 提交失败: {login_response.status_code}")
        return False
    
    login_data = login_response.json()
    if login_data['code'] != 0:
        print(f"❌ 提交失败: {login_data['message']}")
        return False
    
    task_id = login_data['data']['task_id']
    print(f"✅ 任务已创建: {task_id}")
    print(f"   初始状态: {login_data['data']['status']}")
    
    # 步骤 3: 轮询查询任务状态
    print("\n步骤 3: 轮询查询任务状态...")
    max_attempts = 30
    interval = 2
    
    for attempt in range(1, max_attempts + 1):
        print(f"   查询第 {attempt} 次...", end=" ")
        
        status_response = requests.get(
            f"{BASE_URL}/api/face-auth/login/status/{task_id}/"
        )
        
        if status_response.status_code != 200:
            print(f"❌ 查询失败: {status_response.status_code}")
            time.sleep(interval)
            continue
        
        status_data = status_response.json()
        task_status = status_data['data']['status']
        
        print(f"状态: {task_status}")
        
        if task_status == 'success':
            print("\n✅ 人脸识别成功！")
            result = status_data['data']['result']
            print(f"   用户: {result['user']['nickname']}")
            print(f"   匹配距离: {result['match_distance']}")
            print(f"   Token: {result['token'][:20]}...")
            return True
        elif task_status == 'failed':
            print(f"\n❌ 人脸识别失败")
            print(f"   错误: {status_data['data'].get('error', '未知错误')}")
            return False
        elif task_status in ['pending', 'processing']:
            # 继续等待
            time.sleep(interval)
        else:
            print(f"\n❌ 未知状态: {task_status}")
            return False
    
    print("\n❌ 识别超时")
    return False


def main():
    """运行测试"""
    print("\n" + "=" * 60)
    print("   人脸识别异步功能测试")
    print("=" * 60)
    
    try:
        success = test_async_face_login()
        
        print("\n" + "=" * 60)
        if success:
            print("   ✅ 测试通过")
        else:
            print("   ❌ 测试失败")
        print("=" * 60 + "\n")
        
        return success
        
    except requests.exceptions.ConnectionError:
        print("\n❌ 无法连接到后端服务，请确保服务已启动")
        print(f"   服务地址: {BASE_URL}")
        return False
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
