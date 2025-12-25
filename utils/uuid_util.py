import uuid

class UUIDUtil(object):
    #### 基于mac地址生成
    # 无中划线
    @classmethod
    def _uuid1_hex(cls):
        return uuid.uuid1().hex
    # 有中划线
    @classmethod
    def _uuid1(cls):
        return str(uuid.uuid1())

    #### 基于随机数生成
    # 无中划线
    @classmethod
    def _uuid4_hex(cls):
        return uuid.uuid4().hex

    # 有中划线
    @classmethod
    def _uuid4(cls):
        return str(uuid.uuid4())

    #### 基于随机数生成
    # 无中划线
    @classmethod
    def uuid(cls):
        return cls._uuid4_hex()

# if __name__ == "__main__":
#     _id = UUIDUtil()._uuid1_hex()
#     print(f"uuid1: type:{type(_id)} {_id}")
#     _id = UUIDUtil()._uuid1()
#     print(f"uuid1: type:{type(_id)} {_id}")
#     print('')
#     _id = UUIDUtil()._uuid4_hex()
#     print(f"uuid4: type:{type(_id)} {_id}")
#     _id = UUIDUtil()._uuid4()
#     print(f"uuid4: type:{type(_id)} {_id}")

#     _id = UUIDUtil().uuid()
#     print('')
#     print(f"uuid: type:{type(_id)} {_id}")
