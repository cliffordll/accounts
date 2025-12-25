from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any
from typing_extensions import Self
from datetime import datetime

'''
故障返回
'''
class FieldValidatorException(Exception):
    def __init__(self, message="Something went wrong"):
        self.message = message
        super().__init__(self.message)


'''
通用返回格式
'''
class CommonResponse(BaseModel):
    flag: bool
    errCode: int
    errMsg: str
    # resData: Any

    def success(resData: Any=None, errMsg: str="OK"):
        return {"flag": True,
                "errCode": 0,
                "errMsg": errMsg,
                "resData": resData
                }
    
    def fail(errCode: int, errMsg: str, resData: Any=None):
        return {"flag": False,
                "errCode": errCode,
                "errMsg": errMsg,
                "resData": resData
                }

'''
通用分页封装。
由各个模块继承实现
'''
class PageBase(BaseModel):
    page: int                       = Field(default=1, ge=1)
    page_size: int                  = Field(default=10, description='-1时，返回所有数据')

    # 分页。
    limit: int                      = Field(exclude=True, default=0)
    offset: int                     = Field(exclude=True, default=0)
    # 排序。默认根据创建时间倒序。如果该字段不存在，会报错。
    order_by: Optional[str]         = Field(exclude=True, default='created_at')
    is_desc: bool                   = Field(exclude=True, default=False)

	# 实例方法 after
    @model_validator(mode='after')
    def checkout_fields(self) -> Self:
        if self.page_size < 0:
            self.limit = 95536
            self.offset = 0
        else:
            self.limit = self.page_size
            self.offset = self.page_size*(self.page-1)
        return self
    
    # https://fastapi.tiangolo.com/tutorial/schema-extra-example/#body-with-multiple-examples
    model_config = {
            "json_schema_extra": {
                "examples": [
                    {
                        "page": 1,
                        "page_size": 10,
                        "order_by": "created_at",
                        "is_desc": False,
                    },
                    {
                        "page": 1,
                        "page_size": 10,
                        "order_by": "created_at",
                        "username": "name",
                        "is_desc": True,
                    }
                ]
            }
        }

class PageList(PageBase):
    data: List                      = Field(default=[])
    total: int                      = Field(default=0)


class DataBase(BaseModel):
    # created_user: Optional[str]         = Field(exclude=True, default=None, description="数据库中没有这个字段，仅当作用户表属性使用")
    created_by: str                     = Field(description="创建人")
    created_at: Union[datetime, str]    = Field(description="创建时间")
    # updated_user: Optional[str]         = Field(exclude=True, default=None, description="数据库中没有这个字段，仅当作用户表属性使用")
    updated_by: str                     = Field(description="更新人")
    updated_at: Union[datetime, str]    = Field(description="更新时间")


    # # 将 创建人id 转换成 创建人用户名（created_user定义的时候需要在created_by之前）
    # @field_validator('created_by')
    # @classmethod
    # def created_by_validate(cls, val: Any, vals: Any):
    #     user_name = vals.data.get('created_user', None)
    #     if user_name:
    #         return user_name
    #     return val
    
    # # 同上
    # @field_validator('updated_by')
    # @classmethod
    # def updated_by_validate(cls, val: Any, vals: Any):
    #     user_name = vals.data.get('updated_user', None)
    #     if user_name:
    #         return user_name
    #     return val
    
    @field_validator('created_at', 'updated_at')
    @classmethod
    def datetime_validate(cls, val: Any, vals: Any):
        if isinstance(val, datetime):
            return val.strftime("%Y-%m-%d %H:%M:%S")
        return val