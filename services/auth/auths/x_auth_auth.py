# 公有引用
from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from services.auth.auths.abc_auth import ABCAuth
from entities.auth_entities import AuthBase, AuthInput

# 私有引用
from database.auth import TAuths
import uuid
import time

class XAuthAuth(ABCAuth):
    def __init__(self):
        XAuthAuth.length = 0

    # 根据token长度判断 auth_type 是否为api_key
    @classmethod
    def token_type(cls, auth_token: str):
        if len(auth_token) == cls.length:
            return True
        return False

    @classmethod
    def token_create(cls, user_id: str, auth_type: str, auth_input: AuthInput):
        # # 同一个用户只能登录一个
        # super().token_disable_by_user(user_id=user_id, auth_type=auth_type)

        # 创建token（兼容多种token 验证）
        auth_token = cls._generate_token()     # uuid 32位
        auth_base = AuthBase(**auth_input.model_dump(), auth_type=auth_type, auth_token=auth_token)
        db_location = super().token_create(user_id=user_id, auth_base=auth_base)
        if db_location:
            return auth_base
        return None
    
    # 超时时间单位 min
    @classmethod
    def token_check(cls, auth_token: str):
        db_token = cls._token_select_by_token(auth_token=auth_token, status=True)
        if not db_token:
            print(f"XAuthAuth.token_check auth_token:{auth_token} does not exist.")
            return None

        current_ts = int(time.time())
        # print(f"XAuthAuth.token_check auth_token:{auth_token} current_ts:{current_ts}-updated_ts:{db_token.updated_ts}={current_ts-db_token.updated_ts} expired_ts:{db_token.expired_ts}")
        if current_ts-db_token.updated_ts > db_token.expired_ts:
            print(f"XAuthAuth.token_check auth_token:{auth_token} expire.")
            return None
        
        # 更新 update_ts 延迟token 禁用
        cls._token_update_by_id(auth_id=db_token.id, status=True)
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
    #         print(f"XAuthAuth.token_disable_by_token SQLAlchemyError:{str(exc)}")
    #     return count

    #############################################################
    ###  私有函数
    #############################################################
    # 生成token
    # uuid 32位。不加中划线，（专有id，不使用UUIDUtil）
    @classmethod
    def _generate_token(cls):
        XAuthAuth.length = 32
        return str(uuid.uuid4().hex)
    
    # token 查询
    @classmethod
    def _token_select_by_token(cls, auth_token: str, status: bool=True):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TAuths).filter(TAuths.auth_token==auth_token, TAuths.status==status).first()
        except SQLAlchemyError as exc:
            print(f"XAuthAuth.token_select_by_token SQLAlchemyError:{str(exc)}")
        return db_query
    
    # token 时间更新
    @classmethod
    def _token_update_by_id(cls, auth_id: str, status: bool=True):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TAuths).filter(TAuths.id==auth_id).first()
                if db_query:
                    db_query.status     = status
                    db_query.updated_ts = int(time.time())
                    session.commit()
        except SQLAlchemyError as exc:
            print(f"XAuthAuth.token_update_by_status SQLAlchemyError:{str(exc)}")
        return db_query