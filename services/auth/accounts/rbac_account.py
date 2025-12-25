from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from services.auth.accounts.abc_account import ABCAccount

from database.account import TUsers, TUserRoles, TRoles, TRolePerms, TPerms
from entities.account_entities import UserPageBase, RolePageBase, PermPageBase
from entities.accounts.user_entities import UserBase, UserUpdate, UserReset
from entities.accounts.role_entities import RoleBase, RoleUpdate
from entities.accounts.perm_entities import PermBase, PermUpdate

from utils.uuid_util import UUIDUtil

class RBACAccount(ABCAccount):
    #############################################################
    ### 内部使用 不鉴权
    #############################################################
    # 用户查询 根据用户名
    @classmethod
    def user_select_by_name(cls, username: str) -> None | TUsers:
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TUsers).filter(TUsers.username==username).first()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_select_by_name SQLAlchemyError:{str(exc)}")
        return db_query
    
    # 用户查询 根据用户id
    @classmethod
    def user_select_by_id(cls, user_id: str) -> None | TUsers:
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TUsers).filter(TUsers.user_id==user_id).first()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_select_by_id SQLAlchemyError:{str(exc)}")
        return db_query

    @classmethod
    def role_select_by_name(cls, param_name: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TRoles).filter(TRoles.role_name==param_name, TRoles.disabled==0).first()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_select_by_name SQLAlchemyError:{str(exc)}")
        return db_query

    # 根据角色 返回权限列表
    @classmethod
    def perm_select_by_role(cls, role_id: str):
        db_querys = None
        try:
            with SessionLocal() as session:
                # db_querys = session.query(TRolePerms, TPerms)
                db_querys = session.query(TPerms)
                db_querys = db_querys.outerjoin(TRolePerms, TRolePerms.perm_id==TPerms.perm_id)
                db_querys = db_querys.filter(TRolePerms.role_id==role_id).all()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.perm_select_by_role SQLAlchemyError:{str(exc)}")
        return db_querys

    @classmethod
    def perm_select_by_uri(cls, perm_uri: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TPerms).filter(TPerms.perm_uri==perm_uri, TPerms.disabled==0).first()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.perm_select_by_name SQLAlchemyError:{str(exc)}")
        return db_query
        
    #############################################################
    ### 用户管理
    #############################################################
    # 用户创建
    @classmethod
    def user_create(cls, user_id: str, account: str, role_id: str, role_name: str, user_base: UserBase) -> None | TUsers:
        db_location = None
        message = "Ok"
        db_query = cls.user_select_by_name(username=user_base.username)
        if db_query:
            message = f"username:{user_base.username} is exist."
            print(f"RBACAccount.user_create {message}")
            return None, message
        
        print(f"RBACAccount.user_create {user_base.model_dump()}")
        try:
            with SessionLocal() as session:
                new_id = UUIDUtil().uuid()
                db_location = TUsers(**user_base.model_dump(), password=user_base.password,
                                        user_id=new_id, created_by=user_id, updated_by=user_id)

                session.add(db_location)
                session.commit()
                session.refresh(db_location)
        except SQLAlchemyError as exc:
            message = f"SQLAlchemyError:{str(exc)}"
            print(f"RBACAccount.user_create {message}")
            session.rollback()
        return db_location, message
    
    # 用户查询
    @classmethod
    def user_select(cls, user_id: str, account: str, role_id: str, role_name: str, page_base: UserPageBase) -> None | list[TUsers]:
        total = 0
        db_querys = None
        try:
            with SessionLocal() as session:
                db_querys = session.query(TUsers).filter(TUsers.username!="root")
                # 根据名称模糊查询
                if page_base.username:
                    db_querys = db_querys.filter(TUsers.username.like("%"+page_base.username+"%"))
                
                # 排序。默认创建时间升序
                if page_base.is_desc:
                    db_querys = db_querys.order_by(desc(page_base.order_by))
                else:
                    db_querys = db_querys.order_by(asc(page_base.order_by))
                
                total = db_querys.count()
                db_querys = db_querys.limit(page_base.limit).offset(page_base.offset).all()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_select SQLAlchemyError:{str(exc)}")
        return total, db_querys
    
    # 用户删除
    @classmethod
    def user_delete(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: str):
        db_query = None
        try:
            with SessionLocal() as session:
                # db_query = session.query(TUsers).filter(TUsers.user_id==user_param).first()
                db_query = session.query(TUsers).get(user_param)
                if db_query:
                    session.delete(db_query)
                    session.commit()

                # 同时删除用户角色关系表
                cls._user_role_delete_by_user(user_param)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_delete SQLAlchemyError:{str(exc)}")
        return db_query

    # 用户更新
    @classmethod
    def user_update(cls, user_id: str, account: str, role_id: str, role_name: str, user_indb: UserUpdate):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TUsers).get(user_indb.user_id)
                if db_query:
                    db_query.description    = user_indb.description

                    db_query.updated_by      = user_id
                    session.commit()
                    session.refresh(db_query)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_update SQLAlchemyError:{str(exc)}")
        return db_query
    
    # 密码重置
    @classmethod
    def user_reset(cls, user_id: str, account: str, role_id: str, role_name: str, user_indb: UserReset):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TUsers).get(user_indb.user_id)
                if db_query:
                    db_query.password       = user_indb.password

                    db_query.updated_by      = user_id
                    session.commit()
                    session.refresh(db_query)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_reset SQLAlchemyError:{str(exc)}")
        return db_query


    #############################################################
    ### 角色管理
    #############################################################
    @classmethod
    def role_create(cls, user_id: str, account: str, role_id: str, role_name: str, role_base: RoleBase):
        db_location = None
        message = "Ok"
        # 如果角色已经存在 禁止创建
        db_query = cls.role_select_by_name(role_base.role_name)
        if db_query:
            message = f"role_name:{role_base.role_name} is exist."
            print(f"RBACAccount.role_create {message}")
            return None, message
        
        try:
            with SessionLocal() as session:
                role_id = UUIDUtil().uuid()
                db_location = TRoles(**role_base.model_dump(), 
                                        role_id=role_id, created_by=user_id, updated_by=user_id)

                session.add(db_location)
                session.commit()
                session.refresh(db_location)
        except SQLAlchemyError as exc:
            message = f"SQLAlchemyError:{str(exc)}"
            print(f"RBACAccount.role_create {message}")
            session.rollback()
        return db_location, message
    
    @classmethod
    def role_select(cls, user_id: str, account: str, role_id: str, role_name: str, page_base: RolePageBase) -> None | list[TRoles]:
        total = 0
        db_querys = None
        try:
            with SessionLocal() as session:
                db_querys = session.query(TRoles).filter(TRoles.role_name!="root")
                # 根据名称模糊查询
                if page_base.role_name:
                    db_querys = db_querys.filter(TRoles.role_name.like("%"+page_base.role_name+"%"))
                
                # 排序。默认创建时间升序
                if page_base.is_desc:
                    db_querys = db_querys.order_by(desc(page_base.order_by))
                else:
                    db_querys = db_querys.order_by(asc(page_base.order_by))
                
                total = db_querys.count()
                db_querys = db_querys.limit(page_base.limit).offset(page_base.offset).all()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_select SQLAlchemyError:{str(exc)}")
        return total, db_querys
    
    @classmethod
    def role_delete(cls, user_id: str, account: str, role_id: str, role_name: str, param_id: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TRoles).get(param_id)
                if db_query:
                    session.delete(db_query)
                    session.commit()

                # 同时删除 用户角色关系表
                cls._user_role_delete_by_role(param_id)
                # 同时删除 角色权限关系表
                cls._role_perm_delete_by_role(param_id)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_delete SQLAlchemyError:{str(exc)}")
        return db_query

    @classmethod
    def role_update(cls, user_id: str, account: str, role_id: str, role_name: str, role_indb: RoleUpdate):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TRoles).get(role_indb.role_id)
                if db_query:
                    # db_query.role_name      = role_indb.role_name
                    # db_query.parent_id      = role_indb.parent_id
                    db_query.description    = role_indb.description
                    db_query.disable        = role_indb.disabled

                    db_query.updated_by      = user_id
                    session.commit()
                    session.refresh(db_query)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_update SQLAlchemyError:{str(exc)}")
        return db_query

    #############################################################
    ### 权限管理
    #############################################################
    @classmethod
    def perm_create(cls, user_id: str, account: str, role_id: str, role_name: str, perm_base: RoleBase):
        db_location = None
        message = "Ok"
        # 如果角色已经存在 禁止创建
        db_query = cls.perm_select_by_uri(perm_base.perm_uri)
        if db_query:
            message = f"perm_uri:{perm_base.perm_uri} is exist."
            print(f"RBACAccount.perm_create {message}")
            return None, message
        
        try:
            with SessionLocal() as session:
                perm_id = UUIDUtil().uuid()
                db_location = TPerms(**perm_base.model_dump(), 
                                        perm_id=perm_id, created_by=user_id, updated_by=user_id)

                session.add(db_location)
                session.commit()
                session.refresh(db_location)
        except SQLAlchemyError as exc:
            message = f"SQLAlchemyError:{str(exc)}"
            print(f"RBACAccount.perm_create {message}")
            session.rollback()
        return db_location, message

    # 查询 (根据角色名返回权限)
    @classmethod
    def perm_select(cls, user_id: str, account: str, role_id: str, role_name: str, page_base: RolePageBase) -> None | list[TPerms]:
        total = 0
        db_querys = None
        try:
            with SessionLocal() as session:
                db_querys = session.query(TPerms)
                # 根据角色名 返回权限
                if page_base.role_name:
                    db_querys = db_querys.outerjoin(TRolePerms, TRolePerms.perm_id==TPerms.perm_id)
                    db_querys = db_querys.outerjoin(TRoles, TRolePerms.role_id==TRoles.role_id)
                    db_querys = db_querys.filter(TRoles.role_name==page_base.role_name)

                # 根据名称模糊查询
                if page_base.perm_uri:
                    db_querys = db_querys.filter(TPerms.perm_uri.like("%"+page_base.perm_uri+"%"))
                
                # 排序。默认创建时间升序
                if page_base.is_desc:
                    db_querys = db_querys.order_by(desc(page_base.order_by))
                else:
                    db_querys = db_querys.order_by(asc(page_base.order_by))
                
                total = db_querys.count()
                db_querys = db_querys.limit(page_base.limit).offset(page_base.offset).all()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.perm_select SQLAlchemyError:{str(exc)}")
        return total, db_querys
    
    @classmethod
    def perm_delete(cls, user_id: str, account: str, role_id: str, role_name: str, perm_id: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TPerms).get(perm_id)
                if db_query:
                    session.delete(db_query)
                    session.commit()

                # 同时删除 角色权限关系表
                cls._role_perm_delete_by_perm(perm_id)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.perm_delete SQLAlchemyError:{str(exc)}")
        return db_query
    
    @classmethod
    def perm_update(cls, user_id: str, account: str, role_id: str, role_name: str, perm_indb: PermUpdate):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TPerms).get(perm_indb.perm_id)
                if db_query:
                    db_query.perm_name      = perm_indb.perm_name
                    db_query.perm_uri       = perm_indb.perm_uri
                    # db_query.parent_id      = perm_indb.parent_id
                    db_query.description    = perm_indb.description
                    db_query.disabled       = perm_indb.disabled

                    db_query.updated_by      = user_id
                    session.commit()
                    session.refresh(db_query)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.perm_update SQLAlchemyError:{str(exc)}")
        return db_query

    #############################################################
    ### 用户关系绑定
    #############################################################
    # 内部使用 不鉴权
    @classmethod
    def user_role_create(cls, user_id: str, account: str, role_id: str, role_name: str, user_param: str, role_param: str):
        # db_location = cls._user_role_select(user_param, role_param)
        # if db_location:
        #     # print(f"RBACAccount.user_role_create user_id:{user_id} and role_id:{role_id} is exist.")
        #     return db_location
        
        # 绑定之前先删除 原有用户所有关系
        cls._user_role_delete_by_user(user_param)

        db_location = None
        try:
            with SessionLocal() as session:
                id = UUIDUtil().uuid()
                db_location = TUserRoles(id=id, user_id=user_param, role_id=role_param,
                                            created_by=user_id, updated_by=user_id)
                session.add(db_location)
                session.commit()
                session.refresh(db_location)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_role_create SQLAlchemyError:{str(exc)}")
            session.rollback()
        return db_location
    
    # 解绑用户和角色
    @classmethod
    def user_role_delete(self, user_id: str, account: str, role_id: str, role_name: str, user_param: str, role_param: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TUserRoles).filter(TUserRoles.user_id==user_param, TUserRoles.role_id==role_param).first()
                if db_query:
                    session.delete(db_query)
                    session.commit()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_role_delete SQLAlchemyError:{str(exc)}")
        return db_query

    @classmethod
    def _user_role_select(cls, user_id: str, role_id: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TUserRoles).filter(TUserRoles.user_id==user_id, TUserRoles.role_id==role_id).first()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.user_role_select SQLAlchemyError:{str(exc)}")
        return db_query

    # 根据用户删除 用户角色绑定
    @classmethod
    def _user_role_delete_by_user(cls, user_id: str):
        count = 0
        try:
            with SessionLocal() as session:
                db_querys = session.query(TUserRoles).filter(TUserRoles.user_id==user_id).all()
                if len(db_querys) >= 1:
                    for db_query in db_querys:
                        session.delete(db_query)
                    session.commit()
                count = len(db_querys)
        except SQLAlchemyError as exc:
            print(f"ABCAuth.user_role_delete_by_user SQLAlchemyError:{str(exc)}")
        return count
    
    # 根据角色删除 用户角色绑定
    @classmethod
    def _user_role_delete_by_role(cls, role_id: str):
        count = 0
        try:
            with SessionLocal() as session:
                db_querys = session.query(TUserRoles).filter(TUserRoles.role_id==role_id).all()
                if len(db_querys) >= 1:
                    for db_query in db_querys:
                        session.delete(db_query)
                    session.commit()
                count = len(db_querys)
        except SQLAlchemyError as exc:
            print(f"ABCAuth.user_role_delete_by_role SQLAlchemyError:{str(exc)}")
        return count
    
    #############################################################
    ### 角色权限管理
    #############################################################
    @classmethod
    def role_perm_create(cls, user_id: str, account: str, role_id: str, role_name: str, role_param: str, perm_id: str):
        db_location = None
        db_location = cls._role_perm_select(role_param, perm_id)
        if db_location:
            # print(f"RBACAccount.role_perm_create role_id:{role_id} and perm_id:{perm_id} is exist.")
            return db_location

        # # 绑定之前先删除 原有角色所有关系
        # cls._role_perm_delete_by_role(role_param)

        try:
            with SessionLocal() as session:
                id = UUIDUtil().uuid()
                db_location = TRolePerms(id=id, role_id=role_param, perm_id=perm_id,
                                            created_by=user_id, updated_by=user_id)
                session.add(db_location)
                session.commit()
                session.refresh(db_location)
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_perm_create SQLAlchemyError:{str(exc)}")
            session.rollback()
        return db_location

    # 解绑角色和权限
    @classmethod
    def role_perm_delete(cls, user_id: str, account: str, role_id: str, role_name: str, role_param: str, perm_id: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TRolePerms).filter(TRolePerms.role_id==role_param, TRolePerms.perm_id==perm_id).first()
                if db_query:
                    session.delete(db_query)
                    session.commit()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_perm_delete SQLAlchemyError:{str(exc)}")
        return db_query
    
    @classmethod
    def _role_perm_select(cls, role_id: str, perm_id: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TRolePerms).filter(TRolePerms.role_id==role_id, TRolePerms.perm_id==perm_id).first()
        except SQLAlchemyError as exc:
            print(f"RBACAccount.role_perm_select SQLAlchemyError:{str(exc)}")
        return db_query
    
    # 根据角色删除 角色和权限绑定
    @classmethod
    def _role_perm_delete_by_role(cls, role_id: str):
        count = 0
        try:
            with SessionLocal() as session:
                db_querys = session.query(TRolePerms).filter(TRolePerms.role_id==role_id).all()
                if len(db_querys) >= 1:
                    for db_query in db_querys:
                        session.delete(db_query)
                    session.commit()
                count = len(db_querys)
        except SQLAlchemyError as exc:
            print(f"ABCAuth.role_perm_delete_by_role SQLAlchemyError:{str(exc)}")
        return count

    # 根据权限删除 角色和权限绑定
    @classmethod
    def _role_perm_delete_by_perm(cls, perm_id: str):
        count = 0
        try:
            with SessionLocal() as session:
                db_querys = session.query(TRolePerms).filter(TRolePerms.perm_id==perm_id).all()
                if len(db_querys) >= 1:
                    for db_query in db_querys:
                        session.delete(db_query)
                    session.commit()
                count = len(db_querys)
        except SQLAlchemyError as exc:
            print(f"ABCAuth._role_perm_delete_by_perm SQLAlchemyError:{str(exc)}")
        return count