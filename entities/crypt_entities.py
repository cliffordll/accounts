from enum import Enum
from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Union, Optional, Literal, List, Dict, Any

class CryptType(Enum):
    CRYPT_SECRET_NONE           = "none"
    CRYPT_SECRET_SM2            = "sm2"
    CRYPT_SECRET_RSA            = "rsa"
    CRYPT_SECRET_AES            = "aes"
    CRYPT_SECRET_JWT            = "jwt"

class SecretBase(BaseModel):
    terminal: Optional[str]             = Field(default=None)
    crypt_type: str
    secret_key: Union[str, dict]        = Field(description="密钥信息")
    disabled: int                       = Field(default=0, description="状态:1=禁用,0=启用", examples=[0])
    description: Optional[str]          = Field(default=None, description="描述信息")

    class Config:
        from_attributes=True