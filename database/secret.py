from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy import and_, or_, func
from database.engine import Base

class TSecrets(Base):
    __tablename__ = 'secrets'

    id              = Column(String(64), primary_key=True)
    terminal        = Column(String(64), nullable=True, comment="终端信息")
    crypt_type      = Column(String(32), comment="加密类型")
    secret_key      = Column(JSON, comment="密钥")
    disabled        = Column(Integer, default=0, comment='用户状态:1=禁用,0=启用')
    description     = Column(String(64), nullable=True, comment="描述信息")

    created_by      = Column(String(64), nullable=True)
    created_at      = Column(DateTime, default=func.now(), comment="创建时间")
    updated_by      = Column(String(64), nullable=True)
    updated_at      = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")