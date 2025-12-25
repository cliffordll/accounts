
def main():
    '''
    初始化服务

    解决复杂初始化顺序问题的方法：
    在 main 函数中引用模块初始化函数（可能包含全局日志引用），此时可以控制日志初始化的顺序。
    '''

    # 初始化日志
    from utils.logger import basic_logger
    logger = basic_logger(app_name='log')
    logger.trace("这是一条TRACE日志")  # 通常不会显示，除非级别设为TRACE
    logger.debug("这是一条DEBUG日志")
    logger.info("这是一条INFO日志")
    logger.success("这是一条SUCCESS日志")
    logger.warning("这是一条WARNING日志")
    logger.error("这是一条ERROR日志")
    # logger.exception("这是一条EXCEPTION日志")
    logger.critical("这是一条CRITICAL日志")
    
    # 初始化数据库
    from services.setting_service import SettingService
    db_host     = SettingService().get('mysql_host')
    db_port     = SettingService().get('mysql_port')
    db_dbname   = SettingService().get('mysql_dbname')
    db_username = SettingService().get('mysql_username')
    db_password = SettingService().get('mysql_password')
    db_url = f'mysql+pymysql://{db_username}:{db_password}@{db_host}:{db_port}/{db_dbname}'
    logger.info(f"db_url[{db_url}]")

    from database.engine import init_engine
    init_engine(db_url=db_url)

    # 初始化账户系统
    from services.auth.account_service import AccountService
    AccountService().init_account(configpath="configs/account.json")

    # 启动 web server
    from controllers.console.server import run_server
    server_host     = SettingService().get('server_host')
    server_port     = SettingService().get('server_port')
    run_server(svhost=server_host, svport=server_port)

if __name__ == "__main__":
    main()