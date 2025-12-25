from enum import Enum
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any
from datetime import datetime

from entities.common_entities import CommonResponse, PageBase, PageList
from entities.accounts.user_entities import UserInDB
from entities.accounts.role_entities import RoleInDB
from entities.accounts.perm_entities import PermInDB

'''
账户管理类型
'''
### 用户类型
class AccountType(Enum):
    ACCOUNT_NONE            = "none"
    ACCOUNT_RBAC            = 'rbac'
    ACCOUNT_IDAM            = 'idam'

'''
用户管理
'''
### 用户分页查询
class UserPageBase(PageBase):
    username: Optional[str]             = Field(default=None)
    
    class Config:
        all_population_by_field_name = True
        exclude_unset = True

### 用户分页返回
class UserPageList(PageList):
    data: List[UserInDB]                = Field(default=[])

'''
角色管理
'''
### 分页放回封装
class RolePageBase(PageBase):
    role_name: Optional[str]            = Field(default=None)

class RolePageList(PageList):
    data: List[RoleInDB]                = Field(default=[])

'''
访问权限管理
'''
### 分页放回封装
class PermPageBase(PageBase):
    # role_name: Optional[str]            = Field(exclude=True, default=None, description="根据角色返回权限")
    # perm_uri: Optional[str]             = Field(exclude=True, default=None)
    role_name: Optional[str]            = Field(default=None, description="根据角色返回权限")
    perm_uri: Optional[str]             = Field(default=None)

class PermPageList(PageList):
    data: List[PermInDB]                = Field(default=[])

### 统一的返回封装
class AccountResponse(CommonResponse):
    resData: Union[str, UserInDB, RoleInDB, PermInDB, UserPageList, RolePageList, PermPageList, None]