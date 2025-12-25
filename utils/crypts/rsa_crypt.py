from base64 import b64encode, b64decode
# RSA 加密
# pip install pycryptodome # windows上使用的是pycryptodome包。
# pip install pycryptodome # Linux上使用pycrypto包。
from Crypto import Random
from Crypto.Cipher import PKCS1_v1_5
from Crypto.PublicKey import RSA

class RSACrypt(object):
    def __init__(self):
        # print("CipherTool init")
        pass

    # 获取公钥和私钥，返回流数据
    @classmethod
    def key_pair(self):
        random_generator = Random.new().read
        _rsa = RSA.generate(1024, random_generator)

        private_key = _rsa.exportKey()
        public_key = _rsa.publickey().exportKey()
        return private_key, public_key
    
    # 获取公钥和私钥，返回16进制
    @classmethod
    def key_pair_hex(self):
        random_generator = Random.new().read
        _rsa = RSA.generate(1024, random_generator)

        private_key = _rsa.exportKey().hex()
        public_key = _rsa.publickey().exportKey().hex()
        return private_key, public_key

    # 用公钥进行加密
    @classmethod
    def encrypt(self, plain_text: str, public_key: bytes):
        crypt_text = None
        try:
            rsakey = RSA.importKey(public_key)
            _cipher = PKCS1_v1_5.new(rsakey)

            # 加密函数 encrypt 需要使用 bytes 类型数据
            plain_text = plain_text.encode(encoding="utf-8")
            crypt_text = _cipher.encrypt(plain_text)        # 直接输出流数据
        except Exception as ex:
            print(f"RSACrypt.encrypt plain_text:{plain_text} Exception: {ex}")
            crypt_text = None
        return crypt_text
    
    @classmethod
    def encrypt_b64(self, plain_text: str, public_key: bytes):
        crypt_text = None
        try:
            rsakey = RSA.importKey(public_key)
            _cipher = PKCS1_v1_5.new(rsakey)

            # 加密函数 encrypt 需要使用 bytes 类型数据
            plain_text = plain_text.encode(encoding="utf-8")
            crypt_text = _cipher.encrypt(plain_text)
            crypt_text = b64encode(crypt_text).decode(encoding="utf-8") # 将二进制流 转换成b64
        except Exception as ex:
            print(f"RSACrypt.encrypt_b64 plain_text:{plain_text} Exception: {ex}")
            crypt_text = None
        return crypt_text
    
    @classmethod
    def encrypt_hex(self, plain_text: str, public_key: bytes):
        crypt_text = None
        try:
            rsakey = RSA.importKey(public_key)
            _cipher = PKCS1_v1_5.new(rsakey)

            # 加密函数 encrypt 需要使用 bytes 类型数据
            plain_text = plain_text.encode(encoding="utf-8")
            crypt_text = _cipher.encrypt(plain_text)
            crypt_text = crypt_text.hex()           # 将二进制流 转换成16进制
        except Exception as ex:
            print(f"RSACrypt.encrypt_hex plain_text:{plain_text} Exception: {ex}")
            crypt_text = None
        return crypt_text

    # 用私钥进行解密，流数据
    @classmethod
    def decrypt(self, crypt_text: bytes, private_key: bytes):
        plain_text = None
        try:
            rsakey = RSA.importKey(private_key)
            _cipher = PKCS1_v1_5.new(rsakey)

            # random_generator = Random.new().read
            plain_text = _cipher.decrypt(crypt_text, None)
            return plain_text.decode(encoding="utf-8")
        except Exception as ex:
            print(f"RSACrypt.decrypt crypt_text:{crypt_text} Exception: {ex}")
            plain_text = None
        return plain_text
    
    @classmethod
    def decrypt_b64(self, crypt_text: str, private_key: bytes):
        plain_text = None
        try:
            rsakey = RSA.importKey(private_key)
            _cipher = PKCS1_v1_5.new(rsakey)

            crypt_text = b64decode(crypt_text)              # 通过 base64 解码成二进制 bytes
            plain_text = _cipher.decrypt(crypt_text, None)
            return plain_text.decode(encoding="utf-8")
        except Exception as ex:
            print(f"RSACrypt.decrypt_b64 crypt_text:{crypt_text} Exception: {ex}")
            plain_text = None
        return plain_text
    
    @classmethod
    def decrypt_hex(self, crypt_text: str, private_key: bytes):
        plain_text = None
        try:
            rsakey = RSA.importKey(private_key)
            _cipher = PKCS1_v1_5.new(rsakey)

            crypt_text = bytes.fromhex(crypt_text)               # 将16进制 转换成 二进制流
            plain_text = _cipher.decrypt(crypt_text, None)
            return plain_text.decode(encoding="utf-8")
        except Exception as ex:
            print(f"RSACrypt.decrypt_hex crypt_text:{crypt_text} Exception: {ex}")
            plain_text = None
        return plain_text
    
# if __name__ == "__main__":
#     origin_pwd = '123456a?'

#     print(f"############################# RSA #################################")
#     private_key, public_key = RSACrypt().key_pair()
#     # private_key, public_key = RSACrypt().key_pair_hex()
#     # print(f"rsa私钥: {type(private_key)} {private_key}")
#     # print(f"rsa公钥: {type(public_key)} {public_key}")
#     # private_key = bytes.fromhex(private_key)
#     # public_key = bytes.fromhex(public_key)
#     print(f"rsa私钥: {type(private_key)} {private_key}")
#     print(f"rsa公钥: {type(public_key)} {public_key}")

#     encrypted_pwd = RSACrypt().encrypt(plain_text=origin_pwd, public_key=public_key)
#     print(f"rsa加密: {encrypted_pwd}")
#     decrypted_pwd = RSACrypt().decrypt(crypt_text=encrypted_pwd, private_key=private_key)
#     print(f"rsa解密: {decrypted_pwd}")

#     print(f"")
#     encrypted_pwd = RSACrypt().encrypt_b64(plain_text=origin_pwd, public_key=public_key)
#     print(f"rsa加密: {encrypted_pwd}")
#     decrypted_pwd = RSACrypt().decrypt_b64(crypt_text=encrypted_pwd, private_key=private_key)
#     print(f"rsa解密: {decrypted_pwd}")

#     print(f"")
#     encrypted_pwd = RSACrypt().encrypt_hex(plain_text=origin_pwd, public_key=public_key)
#     print(f"rsa加密: {encrypted_pwd}")
#     decrypted_pwd = RSACrypt().decrypt_hex(crypt_text=encrypted_pwd, private_key=private_key)
#     print(f"rsa解密: {decrypted_pwd}")