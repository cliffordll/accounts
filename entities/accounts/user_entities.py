from enum import Enum
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any
from datetime import datetime

from entities.common_entities import CommonResponse, PageBase, PageList, DataBase

### 用户相关的封装
# 创建用户使用
class UserBase(BaseModel):
    username: str                       = Field(..., description="用户名", examples=["username"])
    password: str                       = Field(exclude=True, description="用户密码", examples=["加密密码"])
    description: Optional[str]          = Field(default=None, description="描述信息", examples=["这是新建用户"])
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])

    class Config:
        from_attributes=True

# 查询用户使用
class UserInDB(UserBase, DataBase):
    user_id: str

    created_user: Optional[str]         = Field(exclude=True, default=None, description="数据库中没有这个字段，仅当作用户表属性使用")
    updated_user: Optional[str]         = Field(exclude=True, default=None, description="数据库中没有这个字段，仅当作用户表属性使用")

    role_id: Optional[str]              = Field(default=None, description="角色id")
    role_name: Optional[str]            = Field(default=None, description="用户角色")
    
    # 将 创建人id 转换成 创建人用户名（created_user定义的时候需要在created_by之前）
    @field_validator('created_by')
    @classmethod
    def created_by_validate(cls, val: Any, vals: Any):
        user_name = vals.data.get('created_user', None)
        if user_name:
            return user_name
        return val
    
    # 同上
    @field_validator('updated_by')
    @classmethod
    def updated_by_validate(cls, val: Any, vals: Any):
        user_name = vals.data.get('updated_user', None)
        if user_name:
            return user_name
        return val
    
    @field_validator('created_at', 'updated_at')
    @classmethod
    def datetime_validate(cls, val: Any, vals: Any):
        if isinstance(val, datetime):
            return val.strftime("%Y-%m-%d %H:%M:%S")
        return val

    def model_dump(self, **kwargs):
        return super().model_dump(exclude={"user_id", 'password', 'created_at'}, **kwargs)

# 更新用户使用
class UserUpdate(BaseModel):
    user_id: str
    description: str                  = Field(description="描述信息")

# 用户自己修改密码
class UserModify(BaseModel):
    original: str                   = Field(..., description="旧用户密码", examples=["加密密码"])
    password: str                   = Field(..., description="新用户密码", examples=["加密密码"])

# 重置密码
class UserReset(BaseModel):
    user_id: str
    password: str                   = Field(default="112233a?", description="新用户密码", examples=["加密密码"])