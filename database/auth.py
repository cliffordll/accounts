from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy import and_, or_, func
from database.engine import Base

class TAuths(Base):
    __tablename__ = 'auths'

    id              = Column(String(64), primary_key=True)
    # auth_token      = Column(Text, nullable=False, comment="鉴权信息, 如: access token")
    auth_token      = Column(JSON, nullable=False, comment="鉴权信息, 如: access token")
    auth_type       = Column(String(32), nullable=False, comment="鉴权类型, 如: Bearer")
    disabled        = Column(Integer, default=0, comment='用户状态:1=禁用,0=启用')
    updated_ts      = Column(Integer, comment='编辑时间，时间戳， 同更新时间')
    expired_ts      = Column(Integer, comment='超期时间（可用时长），单位秒')
    belong_to       = Column(String(64), nullable=True, comment="归属于谁")
    parent_id       = Column(String(64), nullable=True, comment="归属于组织id")

    created_by      = Column(String(64))
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64))
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")