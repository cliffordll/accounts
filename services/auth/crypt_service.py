from typing import Union
from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from database.secret import TSecrets
from entities.crypt_entities import CryptType, SecretBase
from utils.crypts.sm2_crypt import SM2Crypt
from utils.crypts.aes_crypt import AESCrypt
from utils.jwt_token import JWTToken
from utils.uuid_util import UUIDUtil

from abc import ABC, abstractmethod


class ABCSecret(ABC):
    def __init__(self):
        pass

    @classmethod
    def secret_create(cls, user_id: str, secret_base: SecretBase):
        db_location = None
        try:
            with SessionLocal() as session:
                db_location = TSecrets(**secret_base.model_dump(), id=UUIDUtil().uuid(),
                                      created_by=user_id, updated_by=user_id)
                session.add(db_location)
                session.commit()
        except SQLAlchemyError as exc:
            print(f"ABCSecret.create SQLAlchemyError:{str(exc)}")
        return db_location
    
    @classmethod
    def secret_select(cls, crypt_type: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TSecrets).filter(TSecrets.crypt_type==crypt_type).first()
        except SQLAlchemyError as exc:
            print(f"ABCSecret.select SQLAlchemyError:{str(exc)}")
        return db_query

    @classmethod
    def secret_key(cls, crypt_type: str):
        secret_base = None
        db_query = cls.secret_select(crypt_type=crypt_type)
        if db_query:
            secret_base = SecretBase.model_validate(db_query)
        else:
            secret_base = cls.secret_create(user_id=None, crypt_type=crypt_type)
        
        if secret_base:
            return secret_base.secret_key
        return ""
    
class SM2Secret(ABCSecret):
    @classmethod
    def secret_create(cls, user_id: str, crypt_type: str):
        private_key, public_key = SM2Crypt().key_pair_hex()
        # print(f"sm2私钥: {type(private_key)} {private_key}")
        # print(f"sm2公钥: {type(public_key)} {public_key}")
        key_pair = {"private_key": private_key, "public_key": public_key}

        secret_base = SecretBase(secret_key=key_pair, crypt_type=crypt_type, disabled=0, description="")
        db_location = super().secret_create(user_id=user_id, secret_base=secret_base)
        if db_location:
            return secret_base
        return None

class JWTSecret(ABCSecret):
    @classmethod
    def secret_create(cls, user_id: str, crypt_type: str):
        secret_key = JWTToken().secret_key()
        # print(f"jwt密钥: {type(secret_key)} {secret_key}")

        secret_base = SecretBase(secret_key=secret_key, crypt_type=crypt_type, disabled=0, description="")
        db_location = super().secret_create(user_id=user_id, secret_base=secret_base)
        if db_location:
            return secret_base
        return None
    
class AESSecret(ABCSecret):
    @classmethod
    def secret_create(cls, user_id: str, crypt_type: str):
        secret_key = AESCrypt().aes_key()
        print(f"aes密钥: {type(secret_key)} {secret_key}")

        secret_base = SecretBase(secret_key=secret_key, crypt_type=crypt_type, disabled=0, description="")
        db_location = super().secret_create(user_id=user_id, secret_base=secret_base)
        if db_location:
            return secret_base
        return None
    

class CryptService(object):
    # 密钥
    @classmethod
    def secret_keys(cls, crypt_type: str):
        keys = None
        if crypt_type == CryptType.CRYPT_SECRET_NONE.value:
            pass
        elif crypt_type == CryptType.CRYPT_SECRET_SM2.value:
            keys = SM2Secret().secret_key(crypt_type=crypt_type)
        elif crypt_type == CryptType.CRYPT_SECRET_JWT.value:
            keys = JWTSecret().secret_key(crypt_type=crypt_type)
        elif crypt_type == CryptType.CRYPT_SECRET_AES.value:
            keys = AESSecret().secret_key(crypt_type=crypt_type)
        else:
            print(f"CryptService.secret_key crypt_type:{crypt_type} does not support.")
        return keys
    
    # 加密
    @classmethod
    def encrypt_hex(cls, plain_text: str, crypt_type: str):
        keys = cls.secret_keys(crypt_type=crypt_type)
        if crypt_type == CryptType.CRYPT_SECRET_NONE.value:
            pass
        elif crypt_type == CryptType.CRYPT_SECRET_SM2.value:
            pass
        elif crypt_type == CryptType.CRYPT_SECRET_AES.value:
            return AESCrypt().encrypt_b64(plain_text=plain_text, aes_key=keys)
        return plain_text
    
    # 解密
    @classmethod
    def decrypt_hex(cls, crypt_text: Union[str, None], crypt_type: Union[str, None]):
        keys = cls.secret_keys(crypt_type=crypt_type)
        if crypt_type == CryptType.CRYPT_SECRET_NONE.value:
            pass
        elif crypt_type == CryptType.CRYPT_SECRET_SM2.value:
            public_key = keys.get("public_key", "")
            private_key = keys.get("private_key", "")
            return SM2Crypt().decrypt_hex(crypt_text=crypt_text, public_key=public_key, private_key=private_key)
        elif crypt_type == CryptType.CRYPT_SECRET_AES.value:
            return AESCrypt().decrypt_b64(crypt_text=crypt_text, aes_key=keys)
        return crypt_text