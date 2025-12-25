from controllers.common import constants as const

from services.auth.auths.abc_auth import ABCAuth
from services.auth.auths.x_auth_auth import XAuthAuth
from services.auth.auths.bearer_auth import BearerAuth
from services.auth.auths.apikey_auth import APIKeyAuth
from entities.auth_entities import AuthType, AuthInput, AuthPageBase

class AuthManager(object):
    # token 解析
    @classmethod
    def token_parse(cls, reqs):
        # 0. 获取 token
        # 0.1. 默认使用 bearer token
        auth_type = AuthType.AUTH_NONE.value
        auth_token = reqs.headers.get(const.HTTP_HEADER_AUTH_X_AUTH, None)

        # 1. 判断是否为 x-auth
        if auth_token:
            auth_type = AuthType.AUTH_X_AUTH.value
            print(f"AuthManager.token_parse auth_type:{auth_type} auth_token:{auth_token} debug.")
            return auth_type, auth_token

        # 2.判断是否为 bearer
        # 2.1. 没有 token 信息。报错
        auth_token = reqs.headers.get(const.HTTP_HEADER_AUTHORIZATION, None)
        if not auth_token:
            print(f"AuthManager.token_parse auth_type:{auth_type} auth_token:{auth_token} error.")
            return auth_type, auth_token

        # 3. 根据长度判断是 api_key还是bearer
        if len(auth_token) == 51+7:
            auth_type = AuthType.AUTH_API_KEY.value
        else:
            auth_type = AuthType.AUTH_BEARER.value
        auth_token = auth_token[7:]

        # 4. 显示 token 信息
        print(f"AuthManager.token_parse auth_type:{auth_type} auth_token:{auth_token} debug.")
        return auth_type, auth_token
    
    # token 解析
    @classmethod
    def token_parse_by_token(cls, auth_token: str):
        # 1. 获取 token 类型
        auth_type = AuthType.AUTH_NONE.value
        if APIKeyAuth().token_type(auth_token):
            auth_type = AuthType.AUTH_API_KEY.value
        elif XAuthAuth().token_type(auth_token):
            auth_type = AuthType.AUTH_X_AUTH.value
        elif BearerAuth().token_type(auth_token):
            auth_type = AuthType.AUTH_BEARER.value

        # 2. 显示 token 信息
        print("AuthManager.token_parse_by_token", auth_type, auth_token)
        return auth_type
    
    # 鉴权token 解析出user_id
    @classmethod
    def token_check(cls, auth_type, auth_token: str):
        # 获取用户 id
        user_id = None
        if auth_type == AuthType.AUTH_X_AUTH.value:
            user_id = XAuthAuth().token_check(auth_token=auth_token)
        elif auth_type == AuthType.AUTH_API_KEY.value:
            user_id = APIKeyAuth().token_check(auth_token=auth_token)
        elif auth_type == AuthType.AUTH_BEARER.value:
            user_id = BearerAuth().token_check(auth_token=auth_token)
        else:
            print(f"AuthManager.token_verify auth_type:{auth_type} does not support.")
        return user_id
    
    # expired_ts 单位为秒
    @classmethod
    def token_create(cls, user_id: str, auth_type: str, auth_input: AuthInput=None):
        if auth_type == AuthType.AUTH_X_AUTH.value:
            return XAuthAuth().token_create(user_id=user_id, auth_type=auth_type, auth_input=auth_input)
        elif auth_type == AuthType.AUTH_API_KEY.value:
            return APIKeyAuth().token_create(user_id=user_id, auth_type=auth_type, auth_input=auth_input)
        elif auth_type == AuthType.AUTH_BEARER.value:
            return BearerAuth().token_create(user_id=user_id, auth_type=auth_type, auth_input=auth_input)
        else:
            print(f"AuthManager.token_create auth_type:{auth_type} does not support.")
        return None
    
    @classmethod
    def token_select(cls, user_id: str, page_base: AuthPageBase):
        # if auth_type == AuthType.AUTH_API_KEY.value:
        #     return APIKeyAuth().token_select(user_id=user_id, auth_type=auth_type, page_base=page_base)
        # else:
        #     print(f"AccessService.token_create auth_type:{auth_type} does not support.")
        # return None
        # return APIKeyAuth().token_select(user_id=user_id, page_base=page_base)
        return ABCAuth().token_select(user_id=user_id, page_base=page_base)

    @classmethod
    def token_disable_by_token(cls, user_id: str, auth_type: str, auth_token: str):
        if auth_type == AuthType.AUTH_X_AUTH.value:
            # return XAuthAuth().token_disable_by_token(auth_token=auth_token)
            return ABCAuth().token_disable_by_token(auth_type=auth_type, auth_token=auth_token)
        elif auth_type == AuthType.AUTH_API_KEY.value:
            # return APIKeyAuth().token_disable_by_token(auth_token=auth_token)
            return ABCAuth().token_disable_by_token(auth_type=auth_type, auth_token=auth_token)
        elif auth_type == AuthType.AUTH_BEARER.value:
            return BearerAuth().token_disable_by_token(auth_type=auth_type, auth_token=auth_token)
        else:
            print(f"AuthManager.token_disable_by_token auth_type:{auth_type} does not support.")
        return -2
        # return ABCAuth().token_disable_by_token(auth_token=auth_token)
    
    @classmethod
    def token_delete(cls, user_id: str, account: str, role_id: str, role_name: str, auth_id: str):
        return ABCAuth().token_delete(user_id, account, role_id, role_name, auth_id)