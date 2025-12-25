# 公有引用
from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from services.auth.auths.abc_auth import ABCAuth
from entities.auth_entities import AuthBase, AuthInput, BearerToken

# 私有引用
from services.auth.crypt_service import CryptService
from entities.crypt_entities import CryptType

from utils.jwt_token import JWTToken


class BearerAuth(ABCAuth):
    def __init__(self):
        BearerAuth.secret_key = CryptService().secret_keys(crypt_type=CryptType.CRYPT_SECRET_JWT.value)
    
    # 根据token长度判断 auth_type 是否为api_key
    @classmethod
    def token_type(cls, auth_token: str):
        if cls.token_check(auth_token):
            return True
        return False
    
    @classmethod
    def token_create(cls, user_id: str, auth_type: str, auth_input: AuthInput):
        # # 同一个用户只能登录一个
        # super().token_disable_by_user(user_id=user_id, auth_type=auth_type)

        # 创建token（兼容多种token 验证） jwt单位min
        access_token = JWTToken().generate_token(token_data=user_id, secret_key=cls.secret_key, expired_ts=auth_input.expired_ts/60)
        refresh_token = JWTToken().generate_refresh(token_data=user_id, secret_key=cls.secret_key)
        auth_base = AuthBase(**auth_input.model_dump(), auth_type=auth_type, auth_token=BearerToken(access_token=access_token, refresh_token=refresh_token))
        db_location = super().token_create(user_id=user_id, auth_base=auth_base)
        if db_location:
            return auth_base
        return None

    @classmethod
    def token_check(cls, auth_token: str):
        user_id = JWTToken().checkout_token(token=auth_token, secret_key=cls.secret_key)
        if not user_id:
            print(f"BearerAuth.token_check auth_token:{auth_token} error")
            return None
        return user_id
    
    @classmethod
    def token_disable_by_token(cls, auth_type: str, auth_token: str):
        count = 0
        user_id = cls.token_check(auth_token=auth_token)
        if user_id:
            return super().token_disable_by_user(user_id=user_id, auth_type=auth_type)

        print(f"BearerAuth.token_disable_by_token user_id:{user_id} is null.")
        return count

    #############################################################
    ###  私有函数
    #############################################################