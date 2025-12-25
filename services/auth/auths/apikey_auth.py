# 公有引用
from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from services.auth.auths.abc_auth import ABCAuth
from entities.auth_entities import AuthBase, AuthInput
from database.auth import TAuths

# 私有引用
from services.auth.crypt_service import CryptService
from entities.crypt_entities import CryptType

from utils.api_key import APIKey
import time

class APIKeyAuth(ABCAuth):
    def __init__(self):
        APIKeyAuth.prefix = "sk-"
        APIKeyAuth.length = 48

    # 根据token长度判断 auth_type 是否为api_key
    @classmethod
    def token_type(cls, auth_token: str):
        # print(f"APIKeyAuth.token_type: len:{len(auth_token)} {auth_token}")
        if len(auth_token) == cls.length+len(cls.prefix):
            return True
        return False

    @classmethod
    def token_create(cls, user_id: str, auth_type: str, auth_input: AuthInput):
        # # 同一个用户只能登录一个
        # super().token_disable_by_user(user_id=user_id, auth_type=auth_type)

        # # 创建token（兼容多种token 验证）
        access_token = APIKey().api_key(prefix=cls.prefix, length=cls.length)
        auth_base = AuthBase(**auth_input.model_dump(), auth_type=auth_type, auth_token=access_token)
        db_location = super().token_create(user_id=user_id, auth_base=auth_base)
        if db_location:
            return auth_base
        return None

    @classmethod
    def token_check(cls, auth_token: str):
        # print(f"ApiKeyAuth.token_check", auth_token)
        db_token = cls._token_select_by_token(auth_token=auth_token, status=True)
        if not db_token:
            print(f"ApiKeyAuth.token_check auth_token:{auth_token} does not exist.")
            return None
        
        current_ts = int(time.time())
        print(f"ApiKeyAuth.token_check auth_token:{auth_token} current_ts:{current_ts}-updated_ts:{db_token.updated_ts}={current_ts-db_token.updated_ts} expired_ts:{db_token.expired_ts}")
        if current_ts-db_token.updated_ts > db_token.expired_ts:
            print(f"ApiKeyAuth.token_check auth_token:{auth_token} expire.")
            return None

        return db_token.belong_to
    
    # @classmethod
    # def token_disable_by_token(cls, auth_type: str, auth_token: str):
    #     count = 0
    #     try:
    #         with SessionLocal() as session:
    #             db_querys = session.query(TAuths).filter(TAuths.auth_token==auth_token, TAuths.status==True).all()
    #             if len(db_querys) >= 1:
    #                 for db_query in db_querys:
    #                     db_query.status     = False
    #                 session.commit()
    #             count = len(db_querys)
    #     except SQLAlchemyError as exc:
    #         print(f"ApiKeyAuth.token_disable_by_token SQLAlchemyError:{str(exc)}")
    #     return count

    #############################################################
    ###  私有函数
    #############################################################
    # token 查询
    @classmethod
    def _token_select_by_token(cls, auth_token: str, status: bool=True):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TAuths).filter(TAuths.auth_token==auth_token, TAuths.status==status).first()
        except SQLAlchemyError as exc:
            print(f"ApiKeyAuth.token_select_by_token SQLAlchemyError:{str(exc)}")
        return db_query