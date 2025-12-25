import os

class APIKey(object):
    def __init__(self):
        pass
    
    # 生成api_key
    @classmethod
    def api_key(cls, prefix: str, length: int=48):
        # 创建密钥变量
        # 生成32字节的随机数
        random_bytes = os.urandom(int(length/2))
        # print("_generate_token", len(random_bytes), random_bytes)
        # 将随机字节转换为十六进制字符串
        random_hex = random_bytes.hex()
        return prefix+"".join(random_hex)
    
# if __name__ == "__main__":
#     SECRET_KEY = APIKey().api_key()
#     print("SECRET_KEY:", len(SECRET_KEY), type(SECRET_KEY), SECRET_KEY)