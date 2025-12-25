from fastapi import APIRouter, Depends, Request
from controllers.console.depends import get_headers
from controllers.common.errors import RespCodeEnum
from controllers.common import constants as const

from entities.auth_entities import AuthType, SecretPublic, AuthResponse, AuthLogin
from entities.crypt_entities import CryptType

from services.auth.auth_service import AuthService
from services.auth.crypt_service import CryptService

from utils.logger import basic_logger
logger = basic_logger()

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    responses={404: {"description": "Not found"}}
)

# 1. 返回加密
# 账户和密码 需要使用该字符串加密
@router.get("/secret", response_model=AuthResponse)
def auth_secret():
    result = AuthResponse
    try:
        crypt_type, public_key = AuthService().public_key()
        logger.info(f"crypt_type:{crypt_type} public_key:{public_key}")
        return result.success(SecretPublic(public_key=public_key, crypt_type=crypt_type))
    except Exception as exc:
        # logger.error(f"auth_secret error: {str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

# 2. 登录接口
# 账户和密码 加密传输
@router.post("/login", response_model=AuthResponse)
def auth_login(user_login: AuthLogin):
    # logger.info(f"auth_login user_login:{user_login}")
    result = AuthResponse
    try:
        # 1. 登录
        auth_base = AuthService().auth_login(user_login.username, user_login.password)
        if not auth_base:
            logger.error(f"auth_login error. username:{user_login.username}")
            return result.fail(RespCodeEnum.AUTHORIZATION_ERROR.code(), RespCodeEnum.AUTHORIZATION_ERROR.message())

        # 2. 返回 token
        # return result.success(resData=auth_base)  # 包含belong_to和parent_id
        return result.success(resData={"auth_token": auth_base.auth_token, "auth_type": auth_base.auth_type})
    except Exception as exc:
        logger.error(f"auth_login error: {str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

# 3. 验证 token 是否有效
@router.get("/token", response_model=AuthResponse)
def auth_token(headers=Depends(get_headers)):
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AuthResponse
    try:
        user_indb = AuthService().auth_token(user_name)
        if not user_indb:
            logger.error(f"auth_token error. username:{user_name}")
            return result.fail(RespCodeEnum.AUTHORIZATION_ERROR.code(), RespCodeEnum.AUTHORIZATION_ERROR.message())
        return result.success(resData=user_indb)
    except Exception as exc:
        # logger.error(f"auth_token error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

# 4. 用户登出
@router.get("/logout", response_model=AuthResponse)
def auth_logout(reqs: Request):
    result = AuthResponse
    try:
        # 返回禁用token的数量 小于0为报错 0为不存在
        count = AuthService().auth_logout(reqs)
        if count < 0:
            logger.error(f"auth_logout error:{count}")
            return result.fail(RespCodeEnum.AUTHORIZATION_ERROR.code(), RespCodeEnum.AUTHORIZATION_ERROR.message())
        return result.success(f"OK. {count} tokens be disbaled.")
    except Exception as exc:
        # logger.error(f"auth_logout error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))