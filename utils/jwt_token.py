from jose import JWTError, jwt
from datetime import datetime, timedelta
import os

class JWTToken(object):
    def __init__(self):
        # 创建用于设定JWT令牌签名算法的变量
        JWTToken.ALGORITHM = "HS256"
        # # 创建设置令牌过期时间变量（单位：分钟）
        # JWTToken.EXPIRE_MINUTES = 30

    # 获取公钥和私钥，返回流数据
    @classmethod
    def secret_key(cls):
        # 创建密钥变量
        # to get a string lJWTTokenike this run:
        # openssl rand -hex 32
        # 生成一个随机的密钥，用于对JWT令牌进行签名

        # 生成32字节的随机数
        random_bytes = os.urandom(32)
        # 将随机字节转换为十六进制字符串
        return random_bytes.hex()

    # 生成 token
    # 创建生成访问令牌的函数
    @classmethod
    def generate_token(cls, token_data: str, secret_key: str, expired_ts: int=1):
        """
        :param data: 需要进行 JWT 令牌加密的数据（解密的时候会用到）
        :param expires_delta: 令牌有效期
        :return: token
        """
        try:
            # 计算token
            # 计算token过期时间
            expire = datetime.utcnow() + timedelta(minutes=expired_ts)
            payload = {
                "typ": "access",
                "sub": token_data,
                "exp": expire
            }
            # # payload = {"sub": sub_data, "exp": expire}
            # print("JWTToken.generate_token", payload)

            # SECRET_KEY：密钥
            # ALGORITHM：JWT令牌签名算法
            encoded_jwt = jwt.encode(payload, secret_key, algorithm=cls.ALGORITHM)
            return encoded_jwt
        except jwt.JWTClaimsError as exc:
            print(f"JWTToken.generate_token JWTClaimsError:{str(exc)}")
        except jwt.ExpiredSignatureError as exc:
            print(f"JWTToken.generate_token ExpiredSignatureError:{str(exc)}")
        except JWTError as exc:
            print(f"JWTToken.generate_token JWTError:{str(exc)}")
        return None

    # 解析 token
    @classmethod
    def checkout_token(cls, token: str, secret_key: str):
        if token.startswith('bearer') or token.startswith('Bearer'):
            token = token[7:]
        
        try:
            payload = jwt.decode(token, secret_key, algorithms=[cls.ALGORITHM])
            print(f"JWTToken.checkout_token payload:{payload}")
            return payload.get("sub", None)
            # return payload
        except jwt.JWTClaimsError as exc:
            print(f"JWTToken.checkout_token JWTClaimsError:{str(exc)}")
        except jwt.ExpiredSignatureError as exc:
            print(f"JWTToken.checkout_token ExpiredSignatureError:{str(exc)}")
        except JWTError as exc:
            print(f"JWTToken.checkout_token JWTError:{str(exc)}")
        return None
    
    # 生成 refresh token
    @classmethod
    def generate_refresh(cls, token_data: str, secret_key: str):
        try:
            payload = {"sub": token_data,
                        "typ": "refresh"}
            encoded_jwt = jwt.encode(payload, secret_key, algorithm=cls.ALGORITHM)
            return encoded_jwt
        except jwt.JWTClaimsError as exc:
            print(f"JWTToken.generate_refresh JWTClaimsError:{str(exc)}")
        except jwt.ExpiredSignatureError as exc:
            print(f"JWTToken.generate_refresh ExpiredSignatureError:{str(exc)}")
        except JWTError as exc:
            print(f"JWTToken.generate_refresh JWTError:{str(exc)}")
        return None
    
    # 验证 refresh token
    @classmethod
    def checkout_refresh(cls, token: str, secret_key: str):
        try:
            payload = jwt.decode(token, secret_key, algorithms=[cls.ALGORITHM])
            if payload["typ"] != "refresh":
                print(f"JWTToken.checkout_refresh {token} is not refresh token.")
                return None
            
            return cls.generate_token(token_data=payload["sub"], secret_key=secret_key)
        except jwt.JWTClaimsError as exc:
            print(f"JWTToken.checkout_refresh JWTClaimsError:{str(exc)}")
        except jwt.ExpiredSignatureError as exc:
            print(f"JWTToken.checkout_refresh ExpiredSignatureError:{str(exc)}")
        except JWTError as exc:
            print(f"JWTToken.checkout_refresh JWTError:{str(exc)}")
        return None

# if __name__ == "__main__":
#     # SECRET_KEY = JWTToken().secret_key()
#     SECRET_KEY = "20c5716ee3cdeb4584087946a191b16be3bf5250a8903abaf9adbfde2060c95c"
#     print("SECRET_KEY:", SECRET_KEY)

#     # 计算token
#     # 计算token过期时间
#     user_id = "test"
#     generate_text = JWTToken().generate_token(token_data=user_id, secret_key=SECRET_KEY)
#     print("generate_text:", generate_text)
#     generate_text = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0eXAiOiJhY2Nlc3MiLCJzdWIiOiJ0ZXN0IiwiZXhwIjoxNzQzMDQ1MjUyfQ.w_GDiiiJXfDLe79U0zx94nGQeaDvTI0hxGyzEHHHBt4"
#     checkout_text = JWTToken().checkout_token(token=generate_text, secret_key=SECRET_KEY)
#     print("checkout_text:", checkout_text)

#     print(f"")
#     generate_refresh = JWTToken().generate_refresh(token_data=user_id, secret_key=SECRET_KEY)
#     print("generate_refresh:", generate_refresh)
#     # generate_refresh = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2NvdW50IjoidGVzdCIsInN1YiI6InJlZnJlc2gifQ.EAVElSXcsMBRJRyferJdbnihWArOQ_SvCxvM_Hd3E5A"
#     checkout_refresh = JWTToken().checkout_refresh(token=generate_refresh, secret_key=SECRET_KEY)
#     print("checkout_refresh:", checkout_refresh)

#     checkout_text = JWTToken().checkout_token(token=checkout_refresh, secret_key=SECRET_KEY)
#     print("checkout_text:", checkout_text)