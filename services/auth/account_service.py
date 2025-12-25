# from sqlalchemy import asc, desc, and_, or_
# from sqlalchemy.exc import SQLAlchemyError
# from database.engine import SessionLocal

# from database.account import TUsers, TUserRoles, TRoles, TRolePerms, TPerms
from entities.account_entities import AccountType, UserPageBase, RolePageBase, PermPageBase
from entities.accounts.user_entities import UserBase, UserUpdate, UserModify, UserReset
from entities.accounts.role_entities import RoleBase, RoleUpdate
from entities.accounts.perm_entities import PermBase, PermUpdate

from services.auth.accounts.rbac_account import RBACAccount

from services.setting_service import SettingService
from services.auth.crypt_service import CryptService
from entities.crypt_entities import CryptType

from utils.logger import basic_logger

class AccountService(object):
    def __init__(self):
        AccountService.max_length = 32      # aes 编码之后为64位
        self.logger = basic_logger()

    def init_account(self, configpath: str="configs/account.json", username: str="root", rolename: str ="root"):
        import os
        import json

        # 更新权限数据
        def init_perm():
            perm_data = []
            # 判断文件是否存在
            if os.path.exists(configpath):
                with open(configpath, 'r', encoding='utf-8') as file:
                    perm_data = json.load(file)

            # 循环遍历配置文件 创建权限
            for perm_item in perm_data:
                role_name   = perm_item.get("role_name", None)
                perm_uri    = perm_item.get("perm_uri", None)
                perm_name   = perm_item.get("perm_name", None)
                if role_name:
                    db_perm = self.perm_select_by_uri(perm_uri=perm_uri)
                    if not db_perm:
                        db_perm, message = self.perm_create(user_id=None, account=None, role_id=None, role_name=None, 
                                                        perm_base=PermBase(perm_uri=perm_uri, perm_name=perm_name, description=""))
                    db_role = self.role_select_by_name(param_name=role_name)

                    # 绑定角色和权限
                    if db_perm and db_role:
                        self.role_perm_create(user_id=None, account=None, role_id=None, role_name=None, 
                                                        role_param=db_role.role_id, perm_id=db_perm.perm_id)

        # 1. 如果root已经存在，退出。登录root可以创建一切
        user_indb = self.user_select_by_name(username=username)
        if not user_indb:
            # 1.1. 创建角色
            db_root, message = self.role_create(user_id=None, account=None, role_id=None, role_name=None, 
                                        role_base=RoleBase(role_name="root", description="超级管理员"))
            db_admin, message = self.role_create(user_id=None, account=None, role_id=None, role_name=None, 
                                        role_base=RoleBase(role_name="admin", description="管理员"))
            db_owner, message = self.role_create(user_id=None, account=None, role_id=None, role_name=None, 
                                        role_base=RoleBase(role_name="owner", description="普通用户"))
            
            # 1.2. 创建root用户, 默认绑定权限
            user_base = UserBase(username=username, password="112233a?", description="")
            db_user, message = self.user_create(user_id=None, account=None, role_id=None, role_name=None, 
                                        user_base=user_base, role_param="root")

        # 2. 更新权限数据
        init_perm()


    #############################################################
    ### 内部使用 不鉴权
    #############################################################
    # 用户查询 根据用户名
    @classmethod
    def user_select_by_name(cls, username: str):
        return RBACAccount().user_select_by_name(username=username)
    
    # 用户查询 根据用户id
    @classmethod
    def user_select_by_id(cls, user_id: str):
        return RBACAccount().user_select_by_id(user_id=user_id)
    
    # 在 main.py 中使用
    @classmethod
    def role_select_by_name(cls, param_name: str):
        return RBACAccount().role_select_by_name(param_name)
    
    # 鉴权 接口访问权限
    @classmethod
    def perm_select_by_role(cls, role_id: str):
        return RBACAccount().perm_select_by_role(role_id)
    
    @classmethod
    def perm_select_by_uri(cls, perm_uri: str):
        return RBACAccount().perm_select_by_uri(perm_uri)

    #############################################################
    ### 用户管理
    #############################################################
    # 用户创建
    @classmethod
    def user_create(cls, user_id: str, account: str, role_id: str, role_name: str, user_base: UserBase, role_param: str):
        # print("AccountService.user_create", user_base)
        # 0. 传输加密数据 解密
        crypt_transmit  = SettingService().get('crypt_transmit')
        crypt_display   = SettingService().get('crypt_display')
        # print(f"AccountService.user_create crypt_transmit:{crypt_transmit} crypt_display:{crypt_display}")

        # 1. 判断用户名密码是否为空
        # 1.1. 解密
        user_base.username = CryptService().decrypt_hex(user_base.username, crypt_transmit)
        user_base.password = CryptService().decrypt_hex(user_base.password, crypt_transmit)
        # print(f"AccountService.user_create decry_type:{crypt_transmit} username:{user_base.username} password:{user_base.password} start")
        # 1.2. 判断
        if not user_base.username or not user_base.password:
            print(f"AccountService.user_create decry_type:{crypt_transmit} username:{user_base.username} or password:{user_base.password} error")
            return None, f"username or password error"
        # 1.3 判断密码长度 不能超过64位
        if len(user_base.username) > cls.max_length or len(user_base.password) > cls.max_length:
            print(f"AccountService.user_create username:{user_base.username} or password:{user_base.password} too langth({cls.max_length}).")
            return None, f"username or password too length({cls.max_length})."

        # 2. 创建用户
        # 2.1. 密码明文转密文存储
        user_base.password = CryptService().encrypt_hex(plain_text=user_base.password, crypt_type=crypt_display)
        # 2.2. 落库
        db_user, message = RBACAccount().user_create(user_id, account, role_id, role_name, user_base)
        # print("AccountService.user_create end", db_user)

        # 3. 默认绑定权限
        db_role = cls.role_select_by_name(role_param)
        if db_user and db_role:
            cls.user_role_create(user_id, account, role_id, role_name, db_user.user_id, db_role.role_id)
        return db_user, message
    
    # 自己修改密码
    @classmethod
    def user_modify(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: UserModify):
        # print("AccountService.user_modify", user_indb)
        # 0. 传输加密数据 解密
        crypt_transmit  = SettingService().get('crypt_transmit')
        crypt_display   = SettingService().get('crypt_display')
        print(f"AccountService.user_modify crypt_transmit:{crypt_transmit} crypt_display:{crypt_display}")

        # 1. 解密新旧密码
        # 1.1. 解密
        password_old = CryptService().decrypt_hex(user_param.original, crypt_transmit)
        password_new = CryptService().decrypt_hex(user_param.password, crypt_transmit)
        print(f"AccountService.user_modify decry_type:{crypt_transmit} password_old:{password_old} password_new:{password_new} start")
        # 1.2. 判断为空
        if not password_old or not password_new:
            print(f"AccountService.user_modify decry_type:{crypt_transmit} password_old:{password_old} password_new:{password_new} error")
            return None
        # 1.3 判断密码长度 不能超过64位
        if len(password_new) > cls.max_length:
            print(f"AccountService.user_create user_id:{user_id} password:{password_new} too langth({cls.max_length}).")
            return None
        # 1.4. 判断新旧密码 是否重复
        if password_old == password_new:
            print(f"AccountService.user_modify password_old:{password_old} password_new:{password_new} does equel.")
            return None

        # 3. 校验老密码是否正确
        db_query = AccountService().user_select_by_id(user_id)
        # 3.1. 查询用户是否存在
        if not db_query:
            print(f"AccountService.user_modify user_id:{user_id} does not exist.")
            return None
        # 3.2. 非本人 禁止修改
        if db_query.user_id != user_id:
            print(f"AccountService.user_modify user_id:{user_id} user_indb:{db_query.user_id} does not equel.")
            return None
        # 3.3. 校验旧密码
        password_indb = CryptService().decrypt_hex(db_query.password, crypt_display)
        if password_old != password_indb:
            print(f"AccountService.user_modify password_input:{password_old} password_indb:{password_indb} does not equel.")
            return None
        
        # 4. 更新密码
        # 4.1. 转密文存储
        password_new = CryptService().encrypt_hex(password_new, crypt_display)
        # 4.2. 落库
        return RBACAccount().user_reset(user_id, account, role_id, role_name, UserReset(user_id=user_id, password=password_new))
    
    # 重置密码
    @classmethod
    def user_reset(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: UserReset):
        # print("AccountService.user_reset", user_param)
        # 0. 传输加密数据 解密
        crypt_transmit  = SettingService().get('crypt_transmit')
        crypt_display   = SettingService().get('crypt_display')
        # print(f"AccountService.user_reset crypt_transmit:{crypt_transmit} crypt_display:{crypt_display}")

        # 1. 解密新密码
        # 1.1. 解密
        password_new = CryptService().decrypt_hex(user_param.password, crypt_transmit)
        # print(f"AccountService.user_reset decry_type:{crypt_transmit} password_new:{password_new} start")
        # 1.2. 判断为空
        if not password_new:
            print(f"AccountService.user_reset decry_type:{crypt_transmit} password_new:{password_new} error")
            return None
        # 1.3 判断密码长度 不能超过64位
        if len(password_new) > cls.max_length:
            print(f"AccountService.user_create user_id:{user_param.user_id} password:{password_new} too langth({cls.max_length}).")
            return None

        # 2. 更新密码
        # 2.1. 转密文存储
        user_param.password = CryptService().encrypt_hex(password_new, crypt_display)
        # 2.2. 落库
        return RBACAccount().user_reset(user_id, account, role_id, role_name, user_param)
    
    # 用户查询
    @classmethod
    def user_select(cls, user_id: str, account: str, role_id: str, role_name: str, page_base: UserPageBase):
        return RBACAccount().user_select(user_id, account, role_id, role_name, page_base)
    
    # 用户删除
    @classmethod
    def user_delete(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: str):
        return RBACAccount().user_delete(user_id, account, role_id, role_name, user_param)

    # 用户更新
    @classmethod
    def user_update(cls, user_id: str, account: str, role_id: str, role_name: str, user_indb: UserUpdate):
        return RBACAccount().user_update(user_id, account, role_id, role_name, user_indb)

    #############################################################
    ### 角色管理
    #############################################################
    @classmethod
    def role_create(cls, user_id: str, account: str, role_id: str, role_name: str, role_base: RoleBase):
        return RBACAccount().role_create(user_id, account, role_id, role_name, role_base)

    @classmethod
    def role_select(cls, user_id: str, account: str, role_id: str, role_name: str, page_base: RolePageBase):
        return RBACAccount().role_select(user_id, account, role_id, role_name, page_base)

    @classmethod
    def role_delete(cls, user_id: str, account: str, role_id: str, role_name: str, param_id: str):
        return RBACAccount().role_delete(user_id, account, role_id, role_name, param_id)
    
    @classmethod
    def role_update(cls, user_id: str, account: str, role_id: str, role_name: str, role_indb: RoleUpdate):
        return RBACAccount().role_update(user_id, account, role_id, role_name, role_indb)

    #############################################################
    ### 访问权限管理
    #############################################################
    @classmethod
    def perm_create(cls, user_id: str, account: str, role_id: str, role_name: str, perm_base: PermBase):
        return RBACAccount().perm_create(user_id, account, role_id, role_name, perm_base)

    @classmethod
    def perm_select(cls, user_id: str, account: str, role_id: str, role_name: str, page_base: PermPageBase):
        return RBACAccount().perm_select(user_id, account, role_id, role_name, page_base)

    @classmethod
    def perm_delete(cls, user_id: str, account: str, role_id: str, role_name: str, perm_id: str):
        return RBACAccount().perm_delete(user_id, account, role_id, role_name, perm_id)
    
    @classmethod
    def perm_update(cls, user_id: str, account: str, role_id: str, role_name: str, perm_indb: PermUpdate):
        return RBACAccount().perm_update(user_id, account, role_id, role_name, perm_indb)

    #############################################################
    ### 关系绑定
    #############################################################
    @classmethod
    def user_role_create(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: str, role_param: str):
        return RBACAccount().user_role_create(user_id, account, role_id, role_name, user_param, role_param)
    
    @classmethod
    def user_role_delete(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: str, role_param: str):
        return RBACAccount().user_role_delete(user_id, account, role_id, role_name, user_param, role_param)

    # 角色id role_param 与 权限id perm_id 绑定
    @classmethod
    def role_perm_create(cls, user_id: str, account: str, role_id: str, role_name: str, role_param: str, perm_id: str):
        return RBACAccount().role_perm_create(user_id, account, role_id, role_name, role_param, perm_id)
    
    @classmethod
    def role_perm_delete(cls, user_id: str, account: str, role_id: str, role_name: str, role_param: str, perm_id: str):
        return RBACAccount().role_perm_delete(user_id, account, role_id, role_name, role_param, perm_id)