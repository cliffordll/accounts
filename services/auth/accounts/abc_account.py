from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from abc import ABC, abstractmethod

from entities.account_entities import UserPageBase, RolePageBase, PermPageBase
from entities.accounts.user_entities import UserBase, UserUpdate
from entities.accounts.role_entities import RoleBase, RoleUpdate
from entities.accounts.perm_entities import PermBase, PermUpdate

class ABCAccount(ABC):
    def __init__(self):
        pass

    @classmethod
    def user_create(cls, user_id: str, user_base: UserBase):
        pass
    
    # 用户查询
    @classmethod
    def user_select(cls, page_base: UserPageBase):
        pass

    # 用户删除
    @classmethod
    def user_delete(cls, user_id: str):
        pass

    # 用户更新
    @classmethod
    def user_update(cls, user_id: str, user_indb: UserUpdate):
        pass

    #############################################################
    ### 角色管理
    #############################################################
    @classmethod
    def role_create(cls, role_id: str, role_base: RoleBase):
        pass

    # 用户查询
    @classmethod
    def role_select(cls, page_base: RolePageBase):
        pass

    # 用户删除
    @classmethod
    def role_delete(cls, role_id: str):
        pass

    # 用户更新
    @classmethod
    def role_update(cls, role_id: str, role_indb: RoleUpdate):
        pass

    #############################################################
    ### 访问权限管理
    #############################################################
    @classmethod
    def perm_create(cls, perm_id: str, perm_base: PermBase):
        pass

    # 用户查询
    @classmethod
    def perm_select(cls, page_base: PermPageBase):
        pass

    # 用户删除
    @classmethod
    def perm_delete(cls, perm_id: str):
        pass

    # 用户更新
    @classmethod
    def perm_update(cls, perm_id: str, perm_indb: PermUpdate):
        pass