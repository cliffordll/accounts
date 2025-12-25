from enum import Enum
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any
from datetime import datetime

from entities.common_entities import CommonResponse, PageBase, PageList, DataBase


# 创建角色使用
class RoleBase(BaseModel):
    role_name: str
    parent_id: Optional[str]            = Field(default=None, description="父角色的id")
    description: Optional[str]          = Field(default=None, description="描述信息")
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])

    class Config:
        from_attributes=True

# 查询角色使用
class RoleInDB(RoleBase, DataBase):
    role_id: str

# 更新角色使用
class RoleUpdate(BaseModel):
    role_id: str
    # role_name: str                      = Field(description="角色名")
    # parent_id: str                      = Field(description="父角色的id")
    description: str                    = Field(description="描述信息")
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])