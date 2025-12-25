from enum import Enum
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any
from datetime import datetime

from entities.common_entities import CommonResponse, PageBase, PageList, DataBase

# 创建访问权限使用
class PermBase(BaseModel):
    perm_name: str                      = Field(..., description="权限名", example="创建用户")
    perm_uri: str                       = Field(..., description="权限路径", example="/account/create")
    parent_id: Optional[str]            = Field(default=None, description="父权限的id")
    description: Optional[str]          = Field(default=None, description="描述信息")
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])

    class Config:
        from_attributes=True

# 查询访问权限使用
class PermInDB(PermBase, DataBase):
    perm_id: str

# 更新访问权限使用
class PermUpdate(BaseModel):
    perm_id: str

    perm_name: str                      = Field(description="权限名", example="创建用户")
    perm_uri: str                       = Field(description="权限路径", example="/account/create")
    # parent_id: str                      = Field(description="父权限的id")
    description: str                    = Field(description="描述信息")
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])