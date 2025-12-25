from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy import and_, or_, func
from database.engine import Base

from database.engine import SessionLocal

class TUsers(Base):
    __tablename__ = 'users'
    __table_args__  = {"mysql_charset":"utf8mb4", "mysql_collate":"utf8mb4_unicode_ci"}

    user_id         = Column(String(64), primary_key=True)
    # account     = Column(String(64))
    username        = Column(String(64), nullable=False)
    password        = Column(String(64), nullable=False)
    # description     = Column(String(64))
    description     = Column(String(64))
    disabled        = Column(Integer, default=0, comment='用户状态:1=禁用,0=启用')

    created_by      = Column(String(64))
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64))
    # 以下三种 自动更新更新时间的方式 都可以
    # updated_at   = Column(DateTime, default=datetime.now(), onupdate=datetime.now(), comment="更新时间")
    # # updated_at   = Column(DateTime, default=func.now(), server_default=func.now(), onupdate=func.now(), comment="更新时间")
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

    @property
    def created_user(self):
        if not self.created_by:
            return None
        
        try:
            with SessionLocal() as session:
                db_query = session.query(TUsers).get(self.created_by)
                if db_query:
                    return db_query.username
        except Exception as e:
            print(f"TUsers.created_user Exception:{str(e)}")
        return None
    
    @property
    def updated_user(self):
        if not self.updated_by:
            return None

        try:
            with SessionLocal() as session:
                db_query = session.query(TUsers).get(self.updated_by)
                if db_query:
                    return db_query.username
        except Exception as e:
            print(f"TUsers.updated_user Exception:{str(e)}")
        return None
    
    @property
    def role_id(self):
        try:
            with SessionLocal() as session:
                db_query = session.query(TUserRoles).filter(TUserRoles.user_id==self.user_id).first()
                if db_query:
                    return db_query.role_id
        except Exception as e:
            print(f"TUsers.role_name Exception:{str(e)}")
        return None

    @property
    def role_name(self):
        try:
            with SessionLocal() as session:
                # db_query = session.query(TUserRoles, TUsers, TRoles)
                # db_query = db_query.outerjoin(TUsers, TUserRoles.user_id==TUsers.user_id).outerjoin(TRoles, TUserRoles.role_id==TRoles.role_id)
                # db_query = db_query.filter(TUserRoles.user_id==self.user_id).first()
                # if len(db_query) == 3:
                #     return db_query[2].role_name

                db_query = session.query(TRoles).filter(TRoles.role_id==self.role_id).first()
                if db_query:
                    return db_query.role_name
        except Exception as e:
            print(f"TUsers.role_name Exception:{str(e)}")
        return None

class TRoles(Base):
    __tablename__ = 'roles'

    role_id         = Column(String(64), primary_key=True, index=True)
    role_name       = Column(String(64), nullable=False, comment="root、admin、owner、group")
    description     = Column(String(128), comment="角色描述，如：root、管理员、拥有者、组")
    parent_id       = Column(String(64), comment="父角色的id")
    disabled        = Column(Integer, default=0, comment='用户状态:1=禁用,0=启用')

    created_by      = Column(String(64))
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64))
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")
    
class TUserRoles(Base):
    __tablename__ = 'user_roles'

    id              = Column(String(64), primary_key=True, index=True)
    user_id         = Column(String(64), nullable=False)
    role_id         = Column(String(64), nullable=False)

    created_by      = Column(String(64))
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64))
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

class TPerms(Base):
    __tablename__ = 'perms'

    perm_id         = Column(String(64), primary_key=True, index=True)
    parent_id       = Column(String(64), comment="父权限的id")
    perm_name       = Column(String(128), nullable=False, comment="访问权限描述，如：创建用户")
    perm_uri        = Column(String(128), nullable=False, comment="URL规则，如：account:create")
    description     = Column(String(128), comment="角色描述，如：root、管理员、拥有者、组")
    disabled        = Column(Integer, default=0, comment='用户状态:1=禁用,0=启用')

    created_by      = Column(String(64))
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64))
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

class TRolePerms(Base):
    __tablename__ = 'role_perms'
    
    id              = Column(String(64), primary_key=True, index=True)
    role_id         = Column(String(64), nullable=False)
    perm_id         = Column(String(64), nullable=False)

    created_by      = Column(String(64))
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64))
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")