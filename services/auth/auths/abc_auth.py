from sqlalchemy import asc, desc, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from database.engine import SessionLocal

from abc import ABC, abstractmethod

from entities.auth_entities import AuthBase, AuthPageBase
from database.auth import TAuths
from utils.uuid_util import UUIDUtil
import time


class ABCAuth(ABC):
    def __init__(self):
        pass

    @classmethod
    def token_create(cls, user_id: str, auth_base: AuthBase):
        # cls.token_disable_by_user(user_id=user_id)

        db_location = None
        try:
            with SessionLocal() as session:
                db_location = TAuths(**auth_base.model_dump(), id=UUIDUtil().uuid(),
                                      created_by=user_id, updated_by=user_id, updated_ts=int(time.time()))
                session.add(db_location)
                session.commit()
        except SQLAlchemyError as exc:
            print(f"ABCAuth.token_create SQLAlchemyError:{str(exc)}")
        return db_location
    
    @classmethod
    def token_select(cls, user_id: str, page_base: AuthPageBase):
        total = 0
        db_querys = None
        try:
            with SessionLocal() as session:
                db_querys = session.query(TAuths).filter(TAuths.auth_type==page_base.auth_type)
                total = db_querys.count()

                # 排序。默认创建时间升序
                if page_base.is_desc:
                    db_querys = db_querys.order_by(desc(page_base.order_by))
                else:
                    db_querys = db_querys.order_by(asc(page_base.order_by))
                
                total = db_querys.count()
                db_querys = db_querys.limit(page_base.limit).offset(page_base.offset).all()
        except SQLAlchemyError as exc:
            print(f"ABCAuth.token_select SQLAlchemyError:{str(exc)}")
        return total, db_querys

    @classmethod
    def token_disable_by_token(cls, auth_type: str, auth_token: str):
        count = 0
        try:
            with SessionLocal() as session:
                db_querys = session.query(TAuths).filter(TAuths.auth_token==auth_token, TAuths.status==True).all()
                if len(db_querys) >= 1:
                    for db_query in db_querys:
                        db_query.status     = False
                    session.commit()
                count = len(db_querys)
        except SQLAlchemyError as exc:
            print(f"ABCAuth.token_disable_by_token SQLAlchemyError:{str(exc)}")
        return count

    # @abstractmethod
    # def token_check(self, user_id: str, auth_type: str):
    #     pass
    
    # 根据用户禁用token
    # 禁用之前的token
    @classmethod
    def token_disable_by_user(cls, user_id: str, auth_type: str):
        count = 0
        try:
            with SessionLocal() as session:
                db_querys = session.query(TAuths).filter(TAuths.belong_to==user_id, TAuths.status==True, TAuths.auth_type==auth_type).all()
                if len(db_querys) >= 1:
                    for db_query in db_querys:
                        db_query.status     = False
                    session.commit()
                count = len(db_querys)
        except SQLAlchemyError as exc:
            print(f"ABCAuth.token_disable_by_user SQLAlchemyError:{str(exc)}")
        return count

    @classmethod
    def token_delete(cls, user_id: str, account: str, role_id: str, role_name: str, auth_id: str):
        db_query = None
        try:
            with SessionLocal() as session:
                db_query = session.query(TAuths).get(auth_id)
                if db_query:
                    session.delete(db_query)
                    session.commit()
        except SQLAlchemyError as exc:
            print(f"ABCAuth.token_delete SQLAlchemyError:{str(exc)}")
        return db_query