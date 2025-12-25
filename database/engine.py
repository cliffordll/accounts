


# 利用sqlalchemy_utils库的create_databse模块
from sqlalchemy_utils import database_exists, create_database

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# sqlalchemy
Base = declarative_base()

# class Engine
# engine = None
# 初始化数据库
# db_url = 'mysql+pymysql://none:none@localhost:3306/mysqldb'
# db_url = 'mysql+pymysql://root:lianap@localhost:3306/spiderdb'
engine = None
def init_engine(db_url: str):
    # engine = create_engine('mysql+pymysql://root:lianap@localhost:3306/spiderdb')
    if not database_exists(db_url):
        create_database(db_url)

    global engine
    engine = create_engine(
        db_url, 
        max_overflow    = 0,         # 超过连接池大小外最多创建的连接
        pool_size       = 16,        # 连接池大小
        pool_timeout    = 5,         # 池中没有线程最多等待的时间，否则报错
        pool_recycle    = -1         # 多久之后对线程池中的线程进行一次连接的回收（重置）
    )

    # 创建表
    Base.metadata.create_all(engine)
    # print(database_exists(engine.url))

# 获取数据库连接
def SessionLocal():
    global engine
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)()