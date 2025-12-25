from fastapi import APIRouter, Depends, Request
from controllers.console.depends import get_headers
from controllers.common.errors import RespCodeEnum
from controllers.common import constants as const

from services.auth.access_service import AccessService
from entities.auth_entities import AuthType, AcceessInput

from entities.auth_entities import AuthPageBase, AuthPageList, AuthResponse

from utils.logger import basic_logger
logger = basic_logger()

router = APIRouter(
    prefix="/access",
    tags=["access"],
    responses={404: {"description": "Not found"}}
)

# 1. 创建 api_key 
@router.post("/create", response_model=AuthResponse)
def access_create(access_input: AcceessInput, headers=Depends(get_headers)):
    print(f"\n\nInfo.access_create access_input:{access_input}")
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AuthResponse
    try:
        db_access = AccessService().token_create(user_id=user_id, auth_type=AuthType.AUTH_API_KEY.value, access_input=access_input)
        logger.debug(f"access_create db_access:{db_access}")
        if not db_access:
            logger.error(f"access_create error.")
            return result.fail(RespCodeEnum.AUTHORIZATION_ERROR.code(), RespCodeEnum.AUTHORIZATION_ERROR.message())
        return result.success(db_access)
    except Exception as exc:
        logger.error(f"access_create error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

# 2. 查询 token(支持所有类型) 
@router.post("/list", response_model=AuthResponse)
def access_select(auth_page: AuthPageBase, headers=Depends(get_headers)):
    # print(f"\n\nInfo.access_select auth_page:{auth_page}")
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AuthResponse
    try:
        total, db_querys = AccessService().token_select(user_id, page_base=auth_page)
        page_list = AuthPageList(**auth_page.model_dump(), total=total, data=db_querys)
        return result.success(resData=page_list)
    except Exception as exc:
        logger.error(f"access_select error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

# 3. 验证 api_key 是否有效（支持所有鉴权类型，但是只返回user_id）
@router.get("/verify", response_model=AuthResponse)
def access_verfify(reqs: Request):
    result = AuthResponse
    try:
        user_id = AccessService().token_verify(reqs=reqs)
        if not user_id:
            logger.error(f"access_verfify error.")
            return result.fail(RespCodeEnum.AUTHORIZATION_ERROR.code(), RespCodeEnum.AUTHORIZATION_ERROR.message())
        return result.success({"user_id":user_id})
    except Exception as exc:
        logger.error(f"access_verfify error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

# 4. 禁用 api_key（支持所有鉴权类型）
@router.get("/disable/{api_key}", response_model=AuthResponse)
def access_disable(api_key: str, headers=Depends(get_headers)):
    # print(f"Info.access_disable api_key:{api_key}")
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AuthResponse
    try:
        count = AccessService().token_disable_by_token(user_id=user_id, auth_token=api_key)
        if count <= 0:
            logger.error(f"access_disable error:{count}")
            return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=f"access_disable error.")
        return result.success(f"OK. {count} tokens be disbaled.")
    except Exception as exc:
        logger.error(f"access_disable error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))
    
@router.delete("/delete/{auth_id}", response_model=AuthResponse, status_code=200)
def access_delete(auth_id: str, headers=Depends(get_headers)):
    # print(f"Info.access_delete auth_id:{auth_id}")
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AuthResponse
    try:
        db_query = AccessService().token_delete(user_id, account, role_id, role_name, auth_id)
        if db_query:
            return result.success(resData=f"OK")
        return result.fail(errCode=RespCodeEnum.NOT_EXIST.code(), errMsg=RespCodeEnum.NOT_EXIST.message('en'))
    except Exception as exc:
        logger.error(f"access_delete error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))