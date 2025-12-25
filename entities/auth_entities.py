from enum import Enum
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any
from datetime import datetime

from entities.common_entities import CommonResponse, PageBase, PageList, DataBase
from entities.crypt_entities import CryptType

### 鉴权类型
class AuthType(Enum):
    AUTH_NONE           = "none"
    AUTH_X_AUTH         = 'x-auth'
    AUTH_BEARER         = 'bearer'
    AUTH_API_KEY        = 'api_key'

### 获取public key
class SecretPublic(BaseModel):
    public_key: Optional[str]
    crypt_type: str                     = Field(default=CryptType.CRYPT_SECRET_NONE.value, description="加密类型")

### 用户登录
class AuthLogin(BaseModel):
    username: str
    password: str
    
    # auth_type: str                      = Field(default=AuthType.AUTH_NONE.value, description="auth token 验证类型")
    # crypt_type: str                     = Field(default=CryptType.CRYPT_SECRET_NONE.value, description="传输加密")
    # # crypt_type: str                     = Field(default=CryptType.CRYPT_SECRET_NONE.value, description="数据库字段加密")

    class Config:
        from_attributes=True


class BearerToken(BaseModel):
    access_token: str
    refresh_token: str


class AuthInput(BaseModel):
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])
    belong_to: str                      = Field(description='归属于，用户id', examples=['11223344556677889900'])
    expired_ts: int                     = Field(description='apikey超时时限，单位秒', examples=[30*60])

# access 创建使用
class AcceessInput(AuthInput):
    parent_id: str                      = Field(description='归属于组织id', examples=['11223344556677889900'])

# 创建数据库字段使用
class AuthBase(AuthInput):
    auth_token: Union[str, BearerToken]
    auth_type: str
    parent_id: Optional[str]            = Field(default=None, description='归属于组织id')
    updated_ts: Optional[int]           = Field(exclude=True, default=None, description='编辑时间，时间戳，同更新时间')       # 内部使用
    # expired_ts: Optional[int]           = Field(default=None, description='apikey超时时限，单位秒分钟', examples=[30])

class AuthInDB(AuthBase, DataBase):
    id: str

    class Config:
        from_attributes=True


### 分页放回封装
class AuthPageBase(PageBase):
    auth_type: Optional[str]            = Field(default=AuthType.AUTH_API_KEY.value, description="校验类型", examples=['api_key', 'bearer'])
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])
    belong_to: Optional[str]            = Field(default=None, description='归属于', examples=['11223344556677889900'])
    parent_id: Optional[str]            = Field(default=None, description='归属于组织id', examples=['11223344556677889900'])

class AuthPageList(PageList):
    data: List[AuthInDB]                = Field(default=[])

### 统一的返回封装
class AuthResponse(CommonResponse):
    resData: Union[str, dict, SecretPublic, AuthBase, AuthPageList, None]