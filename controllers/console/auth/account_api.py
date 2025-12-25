from fastapi import APIRouter, Depends
from controllers.common import constants as const
from controllers.console.depends import get_headers
from controllers.common.errors import RespCodeEnum

from entities.account_entities import AccountResponse, AccountType, UserPageBase, RolePageBase, PermPageBase, UserPageList, RolePageList, PermPageList
from entities.accounts.user_entities import UserBase, UserUpdate, UserModify, UserReset
from entities.accounts.role_entities import RoleBase, RoleUpdate
from entities.accounts.perm_entities import PermBase, PermUpdate
from services.auth.account_service import AccountService

from utils.logger import basic_logger
logger = basic_logger()

router = APIRouter(
    prefix="/account",
    tags=["account"],
    responses={404: {"description": "Not found"}}
)

#############################################################
### 用户管理
#############################################################
@router.post("/user/create", response_model=AccountResponse, status_code=200)
def account_user_create(user_base: UserBase, headers=Depends(get_headers)):
    # print(f"Info.account_user_create user_base:", user_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query, message = AccountService().user_create(user_id, account, role_id, role_name, user_base, "owner")
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=message)
    except Exception as exc:
        logger.error(f"account_user_create error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))
    
@router.put("/user/modify", response_model=AccountResponse, status_code=200)
def account_user_modify(user_param: UserModify, headers=Depends(get_headers)):
    # print(f"Info.account_user_modify user_indb:", user_indb)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().user_modify(user_id, account, role_id, role_name, user_param)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_user_modify error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))
    
@router.put("/user/reset", response_model=AccountResponse, status_code=200)
def account_user_reset(user_indb: UserReset, headers=Depends(get_headers)):
    print(f"Info.account_user_reset user_indb:", user_indb)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().user_reset(user_id, account, role_id, role_name, user_indb)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_user_reset error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.post("/user/list", response_model=AccountResponse, status_code=200)
def account_user_list(user_page: UserPageBase, headers=Depends(get_headers)):
    # print(f"Info.account_user_list user_page:", user_page)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        total, db_querys = AccountService().user_select(user_id, account, role_id, role_name, user_page)
        page_list = UserPageList(**user_page.model_dump(), total=total, data=db_querys)
        return result.success(resData=page_list)
    except Exception as exc:
        logger.error(f"account_user_list error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.delete("/user/delete/{id}", response_model=AccountResponse, status_code=200)
def account_user_delete(id: str, headers=Depends(get_headers)):
    # print(f"Info.account_user_delete user_id:", id)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().user_delete(user_id, account, role_id, role_name, id)
        if db_query:
            return result.success(resData=f"OK")
        return result.fail(errCode=RespCodeEnum.NOT_EXIST.code(), errMsg=RespCodeEnum.NOT_EXIST.message('en'))
    except Exception as exc:
        logger.error(f"account_user_delete error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.put("/user/update", response_model=AccountResponse, status_code=200)
def account_user_update(user_indb: UserUpdate, headers=Depends(get_headers)):
    # print(f"Info.account_user_update user_indb:", user_indb)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().user_update(user_id, account, role_id, role_name, user_indb)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_user_update error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))


#############################################################
### 角色管理
#############################################################
@router.post("/role/create", response_model=AccountResponse, status_code=200)
def account_role_create(role_base: RoleBase, headers=Depends(get_headers)):
    # print(f"Info.account_role_create role_base:", role_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query, message = AccountService().role_create(user_id, account, role_id, role_name, role_base)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=message)
    except Exception as exc:
        logger.error(f"account_role_create error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.post("/role/list", response_model=AccountResponse, status_code=200)
def account_role_list(role_page: RolePageBase, headers=Depends(get_headers)):
    print(f"Info.account_role_list role_page:", role_page)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        total, db_querys = AccountService().role_select(user_id, account, role_id, role_name, role_page)
        page_list = RolePageList(**role_page.model_dump(), total=total, data=db_querys)
        return result.success(resData=page_list)
    except Exception as exc:
        logger.error(f"account_role_list error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.delete("/role/delete/{id}", response_model=AccountResponse, status_code=200)
def account_role_delete(id: str, headers=Depends(get_headers)):
    # print(f"Info.account_role_delete role_id:", id)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().role_delete(user_id, account, role_id, role_name, id)
        if db_query:
            return result.success(resData=f"OK")
        return result.fail(errCode=RespCodeEnum.NOT_EXIST.code(), errMsg=RespCodeEnum.NOT_EXIST.message('en'))
    except Exception as exc:
        logger.error(f"account_role_delete error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.put("/role/update", response_model=AccountResponse, status_code=200)
def account_role_update(role_indb: RoleUpdate, headers=Depends(get_headers)):
    print(f"Info.account_role_update role_indb:", role_indb)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().role_update(user_id, account, role_id, role_name, role_indb)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_role_update error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))


#############################################################
### 访问权限管理
#############################################################
@router.post("/perm/create", response_model=AccountResponse, status_code=200)
def account_perm_create(perm_base: PermBase, headers=Depends(get_headers)):
    # print(f"Info.account_perm_create perm_base:", perm_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query, message = AccountService().perm_create(user_id, account, role_id, role_name, perm_base)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=message)
    except Exception as exc:
        logger.error(f"account_perm_create error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.post("/perm/list", response_model=AccountResponse, status_code=200)
def account_perm_list(perm_page: PermPageBase, headers=Depends(get_headers)):
    print(f"Info.account_perm_list perm_page:", perm_page)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        total, db_querys = AccountService().perm_select(user_id, account, role_id, role_name, perm_page)
        logger.info(f"Info.account_perm_list perm_page:", total)
        page_list = PermPageList(**perm_page.model_dump(), total=total, data=db_querys)
        return result.success(resData=page_list)
    except Exception as exc:
        logger.error(f"account_perm_list error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.delete("/perm/delete/{id}", response_model=AccountResponse, status_code=200)
def account_perm_delete(id: str, headers=Depends(get_headers)):
    # print(f"Info.account_perm_delete perm_id:", id)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().perm_delete(user_id, account, role_id, role_name, id)
        if db_query:
            return result.success(resData=f"OK")
        return result.fail(errCode=RespCodeEnum.NOT_EXIST.code(), errMsg=RespCodeEnum.NOT_EXIST.message('en'))
    except Exception as exc:
        logger.error(f"account_perm_delete error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.put("/perm/update", response_model=AccountResponse, status_code=200)
def account_perm_update(perm_indb: PermUpdate, headers=Depends(get_headers)):
    print(f"Info.account_perm_update perm_indb:", perm_indb)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().perm_update(user_id, account, role_id, role_name, perm_indb)
        if db_query:
            return result.success(resData=db_query)
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_perm_update error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))


#############################################################
### 关系绑定与解绑
#############################################################
@router.get("/user/role/{user_param}/{role_param}", response_model=AccountResponse, status_code=200)
def account_user_role_create(user_param: str, role_param: str, headers=Depends(get_headers)):
    # print(f"Info.account_user_role_create perm_base:", perm_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().user_role_create(user_id, account, role_id, role_name, user_param, role_param)
        if db_query:
            return result.success(resData="OK")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_user_role_create error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.delete("/user/role/{user_param}/{role_param}", response_model=AccountResponse, status_code=200)
def account_user_role_delete(user_param: str, role_param: str, headers=Depends(get_headers)):
    # print(f"Info.account_user_role_delete perm_base:", perm_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().user_role_delete(user_id, account, role_id, role_name, user_param, role_param)
        if db_query:
            return result.success(resData="OK")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_user_role_delete error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))
    
@router.get("/role/perm/{role_param}/{perm_id}", response_model=AccountResponse, status_code=200)
def account_role_perm_create(role_param: str, perm_id: str, headers=Depends(get_headers)):
    # print(f"Info.account_role_perm_create perm_base:", perm_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().role_perm_create(user_id, account, role_id, role_name, role_param, perm_id)
        if db_query:
            return result.success(resData="OK")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_role_perm_create error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))

@router.delete("/role/perm/{role_param}/{perm_id}", response_model=AccountResponse, status_code=200)
def account_role_perm_delete(role_param: str, perm_id: str, headers=Depends(get_headers)):
    # print(f"Info.account_role_perm_delete perm_base:", perm_base)
    user_id     = headers[const.HTTP_HEADER_USER_ID]
    user_name   = headers[const.HTTP_HEADER_USER_NAME]
    role_id     = headers[const.HTTP_HEADER_ROLE_ID]
    role_name   = headers[const.HTTP_HEADER_ROLE_NAME]
    account     = headers[const.HTTP_HEADER_ACCOUNT]
    result = AccountResponse
    try:
        db_query = AccountService().role_perm_delete(user_id, account, role_id, role_name, role_param, perm_id)
        if db_query:
            return result.success(resData="OK")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=RespCodeEnum.UNKNOWN.message())
    except Exception as exc:
        logger.error(f"account_role_perm_delete error:{str(exc)}")
        return result.fail(errCode=RespCodeEnum.UNKNOWN.code(), errMsg=str(exc))