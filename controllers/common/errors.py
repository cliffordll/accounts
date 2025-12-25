from enum import Enum

class RespCodeEnum(Enum):
    SUCCESS             = (0, "OK", "成功")
    UNKNOWN             = (-1, "Unknown Error", "未知错误")

    AUTHORIZATION_ERROR = (1, "User Authentication Error", "用户身份错误")
    NOT_EXIST           = (2, "Does not exist", "记录不存在")
    PARAMETER_ERROR     = (3, "Parameter Error", "参数错误")

    # '''
    # 返回错误码
    # '''
    # @property
    # def code(self):
    #     return self.value[0]

    # '''
    # 返回错误信息, 默认返回中文
    # '''
    # @property
    # def message(self):
    #     return self.value[2]

    '''
    返回错误码
    '''
    def code(self):
        return self.value[0]

    '''
    返回错误信息, 默认返回中文
    '''
    def message(self, langue: str='cn'):
        if langue=='en':
            return self.value[1]
        return self.value[2]