# from sqlalchemy import asc, desc, and_, or_
# from sqlalchemy.exc import SQLAlchemyError
# from database.engine import SessionLocal

from controllers.common import constants as const

from services.auth.auths.auth_manager import AuthManager
from entities.auth_entities import AcceessInput, AuthPageBase


class AccessService(object):
    def __init__(self):
        # # 超时时间单位 min
        # # AccessService.expired_ts = 1            # min 超时
        # AccessService.expired_ts = 24*60        # 1天超时
        pass

    # token校验(返回用户id)
    @classmethod
    def token_verify(cls, reqs):
        auth_type, auth_token = AuthManager().token_parse(reqs=reqs)
        if not auth_type or not auth_token:
            print(f"AccessService.token_verify parse_token error")
            return None

        # 返回 user_id
        return AuthManager().token_check(auth_type, auth_token)

    # token 入库
    @classmethod
    def token_create(cls, user_id: str, auth_type: str, access_input: AcceessInput):
        print(f"AccessService.token_create access_input:{access_input}")
        # FieldValidatorException
        return AuthManager().token_create(user_id, auth_type, access_input)
    
    @classmethod
    def token_select(cls, user_id: str, page_base: AuthPageBase):
        return AuthManager().token_select(user_id=user_id, page_base=page_base)
    
    # 禁用 token
    @classmethod
    def token_disable_by_token(cls, user_id: str, auth_token: str):
        auth_type = AuthManager().token_parse_by_token(auth_token)
        return AuthManager().token_disable_by_token(user_id, auth_type, auth_token)
    
    # 删除
    @classmethod
    def token_delete(cls, user_id: str, account: str, role_id: str, role_name: str, auth_id: str):
        return AuthManager().token_delete(user_id, account, role_id, role_name, auth_id)