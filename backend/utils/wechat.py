"""
微信小程序登录工具
校园快递代取平台 - 微信接口封装
"""

import requests
from django.conf import settings


class WeChatAPI:
    """
    微信小程序 API 封装
    """
    CODE2SESSION_URL = 'https://api.weixin.qq.com/sns/jscode2session'
    
    def __init__(self):
        self.appid = settings.WECHAT_APPID
        self.secret = settings.WECHAT_SECRET
    
    def code2session(self, code):
        """
        通过 code 换取 openid 和 session_key
        
        Args:
            code: 小程序登录时获取的 code
            
        Returns:
            dict: 包含 openid, session_key 等信息
            
        Raises:
            WeChatAPIError: 微信接口调用失败
        """
        params = {
            'appid': self.appid,
            'secret': self.secret,
            'js_code': code,
            'grant_type': 'authorization_code'
        }
        
        try:
            response = requests.get(self.CODE2SESSION_URL, params=params, timeout=10)
            result = response.json()
            
            if 'errcode' in result and result['errcode'] != 0:
                raise WeChatAPIError(
                    code=result.get('errcode'),
                    message=result.get('errmsg', '微信接口调用失败')
                )
            
            return {
                'openid': result.get('openid'),
                'session_key': result.get('session_key'),
                'unionid': result.get('unionid')
            }
        except requests.RequestException as e:
            raise WeChatAPIError(code=-1, message=f'网络请求失败: {str(e)}')


class WeChatAPIError(Exception):
    """
    微信 API 调用异常
    """
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(self.message)


# 全局实例
wechat_api = WeChatAPI()
