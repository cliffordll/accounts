import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import fastapi_cdn_host

from controllers.common import constants as const
from controllers.console.depends import set_headers
from entities.common_entities import CommonResponse, FieldValidatorException
from controllers.common.errors import RespCodeEnum

from controllers.console.auth import auth_api
from controllers.console.auth import access_api
from controllers.console.auth import account_api

from services.auth.auth_service import AuthService

from utils.logger import basic_logger
logger = basic_logger()

app = FastAPI()

# http://localhost:9898/docs 查看接口文档
fastapi_cdn_host.patch_docs(app)

app.include_router(auth_api.router)
app.include_router(access_api.router)
app.include_router(account_api.router)

# 处理接口参数校验异常
@app.exception_handler(FieldValidatorException)
async def custom_exception_handler(request: Request, exc: FieldValidatorException):
    # return JSONResponse(
    #     {'detail': exc.message},
    #     status_code=200  # 或其他适当的HTTP状态码
    # )
    result = CommonResponse
    return JSONResponse(
        result.fail(errCode=RespCodeEnum.PARAMETER_ERROR.code(), errMsg=exc.message),
        status_code=200  # 或其他适当的HTTP状态码
    )


def is_white(path: str):
    white_list =[
        "/auth/secret",
        "/auth/login",
        "/auth/logout",
        "/access/verify",
        "/openapi.json",
        "/docs"
    ]
    return path in white_list

# 接口鉴权
@app.middleware('http')
async def authorization(reqs: Request, handler):
    # print("############11 authorization.headers", reqs.headers)
    # print("############22 authorization.scope", reqs.scope)
    if not is_white(reqs.url.path):
        # 1. 校验token
        # print(f"authorizaiton auth_type:{auth_type} auth_token:{auth_token}")
        user_indb = AuthService().token_verify_with_user(reqs=reqs)
        if not user_indb:
            logger.error(f"authorizaiton error. check token error")
            result = CommonResponse
            return JSONResponse(result.fail(errCode=RespCodeEnum.AUTHORIZATION_ERROR.code(), errMsg=RespCodeEnum.AUTHORIZATION_ERROR.message()), 
                                status_code=200)

        # 2. 校验访问权限
        if not AuthService().perm_check(role_id=user_indb.role_id, role_name=user_indb.role_name, path_uri=reqs.url.path):
            logger.error(f"authorizaiton user_id:{user_indb.user_id} role_name:{user_indb.role_name} path_uri:{reqs.url.path} no access.")
            result = CommonResponse
            return JSONResponse(result.fail(errCode=RespCodeEnum.AUTHORIZATION_ERROR.code(), errMsg=RespCodeEnum.AUTHORIZATION_ERROR.message()), 
                                status_code=200)
        
        # 3. 解析用户信息，放行
        headers = {
            const.HTTP_HEADER_USER_ID :     user_indb.user_id,
            const.HTTP_HEADER_USER_NAME :   user_indb.username,
            const.HTTP_HEADER_ROLE_ID :     user_indb.role_id,
            const.HTTP_HEADER_ROLE_NAME :   user_indb.role_name,
            const.HTTP_HEADER_ACCOUNT :     user_indb.username
        }
        set_headers(reqs, headers)
        
    # print("############33 authorization.headers", reqs.scope)
    resp = await handler(reqs)
    return resp

def run_server(svhost: str="0.0.0.0", svport: int=9898, log_level: str='debug'):
    # http://localhost:9898/docs
    # logger.info(f"host:{svhost} port:{svport}")
    uvicorn.run(app=app, host=svhost, port=svport, log_level=log_level)