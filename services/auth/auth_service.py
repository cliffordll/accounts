from services.auth.auths.auth_manager import AuthManager
from services.setting_service import SettingService
from entities.crypt_entities import CryptType
from services.auth.crypt_service import CryptService

from entities.auth_entities import AuthType, AuthInput
from services.auth.account_service import AccountService
from entities.account_entities import UserInDB

import re

class AuthService(object):
    def __init__(self):
        pass
    
    #############################################################
    ### 鉴权相关
    #############################################################
    # 密钥
    # 根据配置文件 返回sm2 rsa密钥
    @classmethod
    def public_key(cls):
        # 传输加密类型
        crypt_type = SettingService().get('crypt_transmit')
        # print("###############", crypt_type)

        public_key = None
        # 传输不使用加密的时候 不判断 key
        if crypt_type != CryptType.CRYPT_SECRET_NONE.value:
            secret_keys = CryptService().secret_keys(crypt_type=crypt_type)
            public_key = secret_keys.get("public_key", "")
        else:
            print(f"AuthService.public_key transmit no crypt")

        return crypt_type, public_key

    # 用户登录
    @classmethod
    def auth_login(cls, username_input: str, password_input: str):
        # 0. 登录认证类型 与 传输加密类型
        auth_type       = SettingService().get('auth_type')
        crypt_transmit  = SettingService().get('crypt_transmit')
        crypt_display   = SettingService().get('crypt_display')
        expired_ts      = int(SettingService().get('expired_ts'))
        # print(f"AuthService.auth_login auth_type:{auth_type} crypt_transmit:{crypt_transmit} crypt_dispaly:{crypt_display}")

        # 1. 判断用户名密码是否为空
        # 1.1. 用户名密码 传输加密 SM2 RSA
        username_input = CryptService().decrypt_hex(username_input, crypt_transmit) # type: ignore
        password_input = CryptService().decrypt_hex(password_input, crypt_transmit) # type: ignore
        print(f"AuthService.auth_login auth_type:{auth_type} crypt_transmit:{crypt_transmit} username:{username_input} password:{password_input} start")
        # 1.2. 判断用户名密码是否为空
        if not username_input or not password_input:
            print(f"AuthService.auth_login username:{username_input} or password:{password_input} is null")
            return None
        
        # 2. 查询用户是否存在
        db_query = AccountService().user_select_by_name(username_input)
        if not db_query:
            print(f"AuthService.auth_login username:{username_input} does not exist")
            return None

        # 3. 数据库字段 解密密码
        password_indb = CryptService().decrypt_hex(db_query.password, crypt_display) # type: ignore
        if password_input != password_indb:
            print(f"AuthService.auth_login password_input:{password_input} password_indb:{password_indb} does not equel.")
            return None
        # print(f"AuthService.auth_login auth_type:{auth_type} username:{username_input} password:{password_input} login ok.")

        # 4. 创建token（兼容多种token 验证）
        auth_input = AuthInput(disabled=0, belong_to=db_query.user_id, expired_ts=expired_ts)
        print(f"AuthService.auth_login auth_type:{auth_type} auth_input:{auth_input}")
        auth_base = AuthManager().token_create(user_id=db_query.user_id, auth_type=auth_type, auth_input=auth_input)
        if not auth_base:
            print(f"AuthService.auth_login username:{username_input} token_create error.")
            return None
        return auth_base
    
    # 用户鉴权通过 返回用户信息
    @classmethod
    def auth_token(cls, username: str):
        db_query = AccountService().user_select_by_name(username)
        if not db_query:
            print(f"AuthService.auth_token username:{username} does not exist.")
            return None
        return UserInDB.model_validate(db_query).model_dump()
    
    # 用户登出
    # token 禁用
    @classmethod
    def auth_logout(cls, reqs):
        auth_type, auth_token = AuthManager().token_parse(reqs=reqs)
        if not auth_type or not auth_token:
            print(f"AuthService.auth_logout parse_token error")
            return -1
        
        # bearer 禁用用户所有 refresh token
        # apikey x-auth 禁用当前 token
        return AuthManager().token_disable_by_token(user_id=None, auth_type=auth_type, auth_token=auth_token)

    #############################################################
    ### token校验 perm校验
    #############################################################
    # token校验(并返回用户信息)
    @classmethod
    def token_verify_with_user(cls, reqs):
        auth_type, auth_token = AuthManager().token_parse(reqs=reqs)
        if not auth_type or not auth_token:
            print(f"AccessService.token_verify_with_user parse_token error.")
            return None

        # 返回 user_id
        user_id = AuthManager().token_check(auth_type, auth_token)
        if not user_id:
            print(f"AuthService.token_verify_with_user token_check error.")
            return None

        # 查询用户
        db_query = AccountService().user_select_by_id(user_id=user_id)
        if not db_query:
            print(f"AuthService.token_verify_with_user user_id:{user_id} does not exist.")
            return None
        # return UserInDB.model_validate(db_query).model_dump()
        return db_query
    
    # 访问权限校验
    @classmethod
    def perm_check(cls, role_id: str, role_name: str, path_uri: str):
        def diff_path(perm_uri):
            path_arr = path_uri.split('/')
            perm_arr = perm_uri.split('/')

            if len(path_arr) != len(perm_arr):
                # print(f"AuthService.perm_check path_uri:{len(path_arr)} perm_uri:{len(perm_arr)} check error.")
                return False
            # print(f"\nperm_uri:{perm_uri} \npath_uri:{path_uri}")
            # print(f"perm_uri:{perm_arr} \npath_uri:{path_arr}")

            # 所有路径规则匹配 鉴权成功
            for idx, val in enumerate(perm_arr):
                # {id} 这种形式，直接跳过，进行下一个 
                if re.match("{.+}", val):
                    # print("HHHHHH 1", val, path_arr[idx])
                    continue
                else:
                    if path_arr[idx] != val:
                        # print(f"AuthService.perm_check path_uri:{path_uri} perm_uri:{perm_uri} check error.")
                        return False
                    # print("HHHHHH 2", val, path_arr[idx])
            return True

        # root 和 管理员不鉴权
        if role_name == "root" or role_name == "admin":
            return True
        
        db_querys = AccountService().perm_select_by_role(role_id=role_id)
        for db_query in db_querys:
            # uri 完全相等
            if path_uri == db_query.perm_uri:
                # print(f"AuthService.perm_check path_uri:{path_uri} perm_uri:{db_query.perm_uri} check Ok.")
                return True

            # 适配路径参数
            if diff_path(db_query.perm_uri):
                # print(f"AuthService.perm_check path_uri:{path_uri} perm_uri:{db_query.perm_uri} check Ok.")
                return True
        return False