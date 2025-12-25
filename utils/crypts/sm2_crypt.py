from base64 import b64encode, b64decode
# SM2 加密
# pip install gmssl
from gmssl import sm2
import gmalg

###################################################################
## 加密验证工具： https://www.toolhelper.cn/AsymmetricEncryption/SM2
###################################################################
## 旧版（不推荐）
class SM2Tool(object):
    def __init__(self):
        ## SM2 的公私钥
        ## toolhelper 不可用
        # SM2Tool._PRIVATE_KEY = '00B9AB0B828FF68872F21A837FC303668428DEA11DCD1B24429D0C99E24EED83D5'
        # SM2Tool._PUBLIC_KEY = 'B9C9A6E04E9C91F7BA880429273747D7EF5DDEB0BB2FF6317EB00BEF331A83081A6994B8993F3F5D6EADDDB81872266C87C018FB4162F5AF347B483E24620207'

        # hex
        SM2Tool._PRIVATE_KEY = 'f2b5e8fe64dbc3ac512ca380ff2e1872af0100f4fe620f612609727c62d9dba6'
        SM2Tool._PUBLIC_KEY = '04e421a9f7fe6161954f570f820f20fd5b109e5e8c76dc752e96deeeaa81d282dc45c27ff8459a4a8933de02595fc4400c8fdec70d8d2b6359d72264c7745af642'

        SM2Tool._crypt = sm2.CryptSM2(public_key=self._PUBLIC_KEY, private_key=self._PRIVATE_KEY, mode=1)
        # sm2_crypt = sm2.CryptSM2(public_key=public_key, private_key='', mode=1, asn1=True)

    @classmethod
    def public_key(self):
        return self._PUBLIC_KEY
    
    @classmethod
    def private_key(self):
        return self._PUBLIC_KEY

    @classmethod
    def key_pair_hex(self):
        # import os
        # # 生成随机数d作为私钥
        # private_key = os.urandom(32).hex()
        # # 通过私钥生成公钥
        # public_key = sm2.CryptSM2(public_key='', private_key=private_key)
        # return private_key, public_key
    
        # 生成SM2密钥对
        _sm2 = gmalg.SM2()
        private_key, public_key = _sm2.generate_keypair()
        private_key = private_key.hex()
        public_key = public_key.hex()
        return private_key, public_key

    # 加密函数
    @classmethod
    def encrypt(self, info: str):
        encode_info = ""
        try:
            encode_info = self._crypt.encrypt(info.encode(encoding="utf-8"))
            encode_info = b64encode(encode_info).decode()   # 将二进制 bytes 通过 base64 编码
        except Exception as ex:
            print(f"encrypt Exception: {ex}")
        return encode_info
    
    @classmethod
    def encrypt_hex(self, info: str):
        encode_info = ""
        try:
            encode_info = self._crypt.encrypt(info.encode(encoding="utf-8"))
            encode_info = encode_info.hex()                 # 将二进制流 转换成16进制
        except Exception as ex:
            print(f"encrypt_hex Exception: {ex}")
        return encode_info

    # 解密函数
    @classmethod
    def decrypt(self, info: str):
        decode_info = ""
        try:
            decode_info = b64decode(info.encode())          # 通过 base64 解码成二进制 bytes
            decode_info = self._crypt.decrypt(decode_info).decode(encoding="utf-8")
        except Exception as ex:
            print(f"decrypt Exception: {ex}")
        return decode_info
    
    # 解密函数
    @classmethod
    def decrypt_hex(self, info: str):
        decode_info = ""
        try:
            decode_info = bytes.fromhex(info)               # 将16进制 转换成 二进制流
            decode_info = self._crypt.decrypt(decode_info).decode(encoding="utf-8")
        except Exception as ex:
            print(f"decrypt_hex Exception: {ex}")
        return decode_info
    
## 新版（推荐）
class SM2Crypt(object):
    def __init__(self, mode=1):
        SM2Crypt._mode = mode
        # SM2Crypt._cryptor = sm2.CryptSM2(public_key=public_key, private_key='', mode=1, asn1=True)

    @classmethod
    def key_pair_hex(self):
        # import os
        # # 生成随机数d作为私钥
        # private_key = os.urandom(32).hex()
        # # 通过私钥生成公钥
        # public_key = sm2.CryptSM2(public_key='', private_key=private_key)
        # return private_key, public_key
    
        # 生成SM2密钥对
        _sm2 = gmalg.SM2()
        private_key, public_key = _sm2.generate_keypair()
        private_key = private_key.hex()
        public_key = public_key.hex()
        return private_key, public_key

    @classmethod
    def encrypt_hex(self, plain_text: str, public_key: str):
        crypt_text = None
        try:
            _cryptor = sm2.CryptSM2(public_key=public_key, private_key='', mode=self._mode)
            # crypt_text = self._cryptor.encrypt(plain_text.encode(encoding="utf-8"))
            crypt_text = _cryptor.encrypt(plain_text.encode(encoding="utf-8"))
            crypt_text = crypt_text.hex()                                       # 将二进制流 转换成16进制
        except Exception as ex:
            print(f"SM2Crypt.encrypt_hex plain_text:{plain_text} Exception: {ex}")
            crypt_text = None
        return crypt_text
    
    # 加密函数
    @classmethod
    def encrypt_b64(self, plain_text: str, public_key: str):
        crypt_text = None
        try:
            _cryptor = sm2.CryptSM2(public_key=public_key, private_key='', mode=self._mode)
            # crypt_text = self._cryptor.encrypt(plain_text.encode(encoding="utf-8"))
            crypt_text = _cryptor.encrypt(plain_text.encode(encoding="utf-8"))
            crypt_text = b64encode(crypt_text).decode(encoding="utf-8")         # 将二进制 bytes 通过 base64 编码
        except Exception as ex:
            print(f"SM2Crypt.encrypt_b64 plain_text:{plain_text} Exception: {ex}")
            crypt_text = None
        return crypt_text
    
    # 解密函数
    @classmethod
    def decrypt_hex(self, crypt_text: str, public_key: str, private_key: str):
        plain_text = None
        try:
            plain_text = bytes.fromhex(crypt_text)                              # 将16进制 转换成 二进制流
            # plain_text = self._cryptor.decrypt(plain_text).decode(encoding="utf-8")
            _cryptor = sm2.CryptSM2(public_key=public_key, private_key=private_key, mode=self._mode)
            plain_text = _cryptor.decrypt(plain_text).decode(encoding="utf-8")
        except Exception as ex:
            print(f"SM2Crypt.decrypt_hex crypt_text:{crypt_text} Exception: {ex}")
            plain_text = None
        return plain_text

    # 解密函数
    @classmethod
    def decrypt_b64(self, crypt_text: str, public_key: str, private_key: str):
        plain_text = None
        try:
            plain_text = b64decode(crypt_text.encode(encoding="utf-8"))          # 通过 base64 解码成二进制 bytes
            # plain_text = self._crypt.decrypt(plain_text).decode(encoding="utf-8")
            _cryptor = sm2.CryptSM2(public_key=public_key, private_key=private_key, mode=self._mode)
            plain_text = _cryptor.decrypt(plain_text).decode(encoding="utf-8")
        except Exception as ex:
            print(f"SM2Crypt.decrypt_b64 crypt_text:{crypt_text} Exception: {ex}")
            plain_text = None
        return plain_text
    
# if __name__ == "__main__":
#     origin_pwd = '123456a?'

#     print(f"############################# SM2 #################################")
#     # private_key, public_key = SM2Crypt().key_pair_hex()
#     private_key = 'f2b5e8fe64dbc3ac512ca380ff2e1872af0100f4fe620f612609727c62d9dba6'
#     public_key = '04e421a9f7fe6161954f570f820f20fd5b109e5e8c76dc752e96deeeaa81d282dc45c27ff8459a4a8933de02595fc4400c8fdec70d8d2b6359d72264c7745af642'
#     print(f"sm2私钥: {type(private_key)} {private_key}")
#     print(f"sm2公钥: {type(public_key)} {public_key}")

#     print(f"")
#     # 加密
#     encrypted_hex = SM2Crypt().encrypt_hex(plain_text=origin_pwd, public_key=public_key)
#     print(f"sm2加密: {encrypted_hex}")
#     # 解密
#     decrypted_pwd = SM2Crypt().decrypt_hex(crypt_text=encrypted_hex, public_key=public_key, private_key=private_key)
#     print(f"sm2解密: {decrypted_pwd}")

#     print(f"")
#     # 加密
#     encrypted_hex = SM2Crypt().encrypt_b64(plain_text=origin_pwd, public_key=public_key)
#     print(f"sm2加密: {encrypted_hex}")
#     # 解密
#     decrypted_pwd = SM2Crypt().decrypt_b64(crypt_text=encrypted_hex, public_key=public_key, private_key=private_key)
#     print(f"sm2解密: {decrypted_pwd}")