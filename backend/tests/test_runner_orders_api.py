"""
测试跑腿员订单接口返回的数据结构
"""
import requests
import json

# 配置
BASE_URL = 'http://localhost:8000'
# 请替换为实际的跑腿员 token
TOKEN = 'your_runner_token_here'

def test_runner_orders():
    """测试跑腿员订单列表接口"""
    url = f'{BASE_URL}/api/orders/runner/'
    headers = {
        'Authorization': f'Bearer {TOKEN}',
        'Content-Type': 'application/json'
    }
    
    response = requests.get(url, headers=headers)
    print(f'状态码: {response.status_code}')
    print(f'响应内容:')
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
    # 检查数据结构
    if response.status_code == 200:
        data = response.json()
        if 'data' in data and 'results' in data['data']:
            orders = data['data']['results']
            if orders:
                print(f'\n第一个订单的字段:')
                first_order = orders[0]
                for key, value in first_order.items():
                    print(f'  {key}: {value} (类型: {type(value).__name__})')

if __name__ == '__main__':
    test_runner_orders()
