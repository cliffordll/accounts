from base64 import b64encode, b64decode
# AES 加密
# pip install pycryptodome # windows上使用的是pycryptodome包。
# pip install pycryptodome # Linux上使用pycrypto包。
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import os

class AESCrypt(object):
    def __init__(self):
        # AESTool._mode = AES.MODE_CBC          # 2
        AESCrypt._mode = AES.MODE_ECB           # 1

    # 获取公钥和私钥，返回流数据
    @classmethod
    def aes_key(cls):
        # 创建密钥变量
        # 生成32字节的随机数
        random_bytes = os.urandom(16)
        # 将随机字节转换为十六进制字符串
        random_b64 = b64encode(random_bytes).decode(encoding='utf-8').lower()
        return random_b64
    
        # return b64encode(os.urandom(22)).decode('utf-8')[:22]  # 转换为base64编码的字符串，并取前24个字符作为随机字符串
    
    # 加密函数
    @classmethod
    def encrypt_b64(cls, plain_text: str, aes_key: str):
        crypt_text = None
        # cryptor = AES.new(key.encode("utf8"), mode, IV.encode("utf8"))
        # self.ciphertext = cryptor.encrypt(bytes(pad(text), encoding="utf8"))
        # #AES加密时候得到的字符串不一定是ascii字符集的，输出到终端或者保存时候可能存在问题，使用base64编码
        # return base64.b64encode(self.ciphertext)
        try:
            plain_text = plain_text.encode(encoding="utf8")
            plain_text = pad(plain_text, AES.block_size)
            
            # 初始化 AES
            _cryptor = AES.new(b64decode(aes_key), cls._mode)

            crypt_text = _cryptor.encrypt(plain_text)
            crypt_text = b64encode(crypt_text).decode(encoding="utf8")
        except Exception as ex:
            print(f"AESCrypt.encrypt_b64 plain_text:{plain_text} Exception: {ex}")
            crypt_text = None
        return crypt_text

    #加密函数
    @classmethod
    def decrypt_b64(cls, crypt_text: str, aes_key: str):
        plain_text = None
        # decode = base64.b64decode(text)
        # cryptor = AES.new(self.key.encode("utf8"), self.mode, IV.encode("utf8"))
        # plain_text = cryptor.decrypt(decode)
        # return unpad(plain_text)
        try:
            crypt_text = b64decode(crypt_text)

            # 初始化 AES
            _cryptor = AES.new(b64decode(aes_key), cls._mode)

            plain_text = _cryptor.decrypt(crypt_text)
            plain_text = unpad(plain_text, AES.block_size).decode(encoding="utf8")
        except Exception as ex:
            print(f"AESCrypt.decrypt_b64 crypt_text:{crypt_text} Exception: {ex}")
            plain_text = None
        return plain_text
    
# if __name__ == "__main__":
#     origin_pwd = '123456a?'

#     print(f"############################# AES #################################")
#     aes_key = "openstationanddeepseek=="
#     print("1111", len(aes_key), type(aes_key))
#     print(f"aes密钥: {aes_key}")
#     aes_key = AESCrypt().aes_key()
#     print("1112", len(aes_key), type(aes_key))
#     print(f"aes密钥: {aes_key}")
#     # aes_key += "=="
#     # print("1113", len(aes_key), type(aes_key))
#     # print(f"aes密钥: {aes_key}")

#     print(f"")
#     # 加密
#     encrypted_pwd = AESCrypt().encrypt_b64(plain_text=origin_pwd, aes_key=aes_key)
#     print(f"aes加密: {encrypted_pwd}")
#     # 解密
#     decrypted_pwd = AESCrypt().decrypt_b64(crypt_text=encrypted_pwd, aes_key=aes_key)
#     print(f"aes解密: {decrypted_pwd}")