"""
loguru_logger.py
Loguru 日志封装类
支持：控制台输出、文件输出、JSON格式、日志轮转、日志压缩等
"""

import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Union, Dict, Any
from loguru import logger
import json

class LoguruLogger:
    """Loguru 日志封装类"""

    def __init__(
        self,
        log_dir: str = "logs",
        log_file: str = "app",
        level: str = "INFO",
        console_output: bool = True,
        file_output: bool = True,
        json_format: bool = False,
        rotation: str = "10 MB",
        retention: str = "30 days",
        compression: str = "zip",
        serialize: bool = False
    ):
        """
        初始化日志记录器
        
        Args:
            name: 应用/模块名称
            log_dir: 日志目录
            level: 日志级别
            console_output: 是否输出到控制台
            file_output: 是否输出到文件
            json_format: 是否使用JSON格式
            rotation: 日志轮转条件
            retention: 日志保留时间
            compression: 日志压缩格式
            serialize: 是否序列化为JSON
        """
        self.log_file = log_file
        self.log_dir = Path(log_dir)
        self.level = level
        self.serialize = serialize
        
        # 移除默认的处理器
        logger.remove()
        
        # 创建日志目录
        if file_output:
            self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # 添加控制台处理器
        if console_output:
            self._add_console_handler(level, json_format)
        
        # 添加文件处理器
        if file_output:
            self._add_file_handlers(level, rotation, retention, compression, json_format)
        
        # 配置额外字段
        logger.configure(extra={"app": log_file})
        
        # 绑定实例方法
        self.debug = logger.debug
        self.info = logger.info
        self.warning = logger.warning
        self.error = logger.error
        self.critical = logger.critical
        self.exception = logger.exception
        self.success = logger.success  # loguru 特有
        self.log = logger.log
        self.catch = logger.catch
    
    def _add_console_handler(self, level: str, json_format: bool = False):
        """添加控制台处理器"""
        if json_format:
            format_str = "{message}"
        else:
            format_str = (
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                "<level>{message}</level>"
            )
        
        logger.add(
            sys.stderr,
            format=format_str,
            level=level,
            colorize=True,
            backtrace=True,
            diagnose=True,
            serialize=self.serialize
        )
    
    def _add_file_handlers(self, level: str, rotation: str, retention: str, 
                          compression: str, json_format: bool = False):
        """添加文件处理器"""
        # 所有日志文件
        if json_format:
            log_format = "{message}"
            # print("###################", log_format)
        else:
            log_format = (
                "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
                "{level: <8} | "
                "{name}:{function}:{line} | "
                "{message}"
            )
        
        logger.add(
            self.log_dir / f"{self.log_file}.log",
            format=log_format,
            level=level,
            rotation=rotation,
            retention=retention,
            compression=compression,
            backtrace=True,
            diagnose=True,
            serialize=self.serialize,
            encoding="utf-8"
        )
        
        # 错误日志单独文件
        logger.add(
            self.log_dir / f"{self.log_file}.error.log",
            format=log_format,
            level="ERROR",
            rotation=rotation,
            retention=retention,
            compression=compression,
            backtrace=True,
            diagnose=True,
            serialize=self.serialize,
            encoding="utf-8"
        )
        
        # 调试日志单独文件（如果需要）
        if level == "DEBUG":
            logger.add(
                self.log_dir / f"{self.log_file}.debug.log",
                format=log_format,
                level="DEBUG",
                rotation=rotation,
                retention="7 days",
                compression=compression,
                backtrace=True,
                diagnose=True,
                serialize=self.serialize,
                encoding="utf-8"
            )
    
    def get_logger(self):
        """获取 logger 实例"""
        return logger
    
    def bind_context(self, **kwargs):
        """绑定上下文信息"""
        return logger.bind(**kwargs)
    
    def contextualize(self, **kwargs):
        """添加上下文信息（使用 with 语句）"""
        return logger.contextualize(**kwargs)
    
    def patch(self, record):
        """修改日志记录"""
        record["extra"]["app"] = self.log_file
        return True
    
    def log_with_fields(self, level: str, message: str, **fields):
        """记录带额外字段的日志"""
        logger.bind(**fields).log(level, message)
    
    def exception_with_context(self, message: str, exception: Exception, **context):
        """记录异常和上下文信息"""
        logger.bind(error_type=type(exception).__name__, **context).exception(message)
    
    def performance_log(self, func):
        """性能日志装饰器"""
        import time
        from functools import wraps
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                # logger.bind(
                #     function=func.__name__,
                #     execution_time=f"{execution_time:.3f}s"
                # ).info(f"Function:{func.__name__} executed:{execution_time:.3f}s successfully")
                logger.info(f"Function:{func.__name__} executed:{execution_time:.3f}s successfully")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                # logger.bind(
                #     function=func.__name__,
                #     execution_time=f"{execution_time:.3f}s"
                # ).exception(f"Function:{func.__name__} executed:{execution_time:.3f}s failed")
                logger.exception(f"Function:{func.__name__} executed:{execution_time:.3f}s failed")
                raise e
        
        return wrapper


# 单例模式的全局日志实例
_default_logger = None
def get_logger(
        log_dir: str = "logs",
        log_file: str = "app",
        level: str = None,
        **kwargs
        ) -> LoguruLogger:
    """
    获取全局日志实例（单例模式）
    
    Args:
        log_file: 应用名称
        log_dir: 日志目录
        level: 日志级别，从环境变量读取或使用默认值
        **kwargs: 其他参数传递给 LoguruLogger
        
    Returns:
        LoguruLogger 实例
    """
    global _default_logger
    
    if level is None:
        # 从环境变量读取日志级别
        level = os.getenv("LOG_LEVEL", "INFO").upper()
    
    if _default_logger is None:
        _default_logger = LoguruLogger(
            log_dir=log_dir,
            log_file=log_file,
            level=level,
            **kwargs
        )
    
    return _default_logger


# 快捷函数
def setup_logging(**kwargs):
    """快速设置日志"""
    return get_logger(**kwargs)


# 示例1：基本使用
def demo_basic_usage():
    """基本使用示例"""
    # 获取日志实例
    log = get_logger(log_file="myapp", level="DEBUG")
    
    # 不同级别的日志
    log.debug("这是一条调试信息")
    log.info("这是一条普通信息")
    log.success("这是一条成功信息")
    log.warning("这是一条警告信息")
    log.error("这是一条错误信息")
    
    # 带额外字段的日志
    log.info("用户操作", user_id=123, action="login", ip="192.168.1.1")
    
    # 异常记录
    try:
        result = 1 / 0
    except Exception as e:
        log.exception("计算错误", exc_info=str(e))
    
    # 使用上下文管理器添加上下文
    with log.contextualize(request_id="req_123", session_id="sess_456"):
        log.info("处理请求")
        log.info("请求处理完成")

import time
import random
# 示例2：性能监控装饰器
def demo_performance_monitoring():
    """性能监控示例"""
    log = get_logger(log_file="performance_demo", level="INFO")
    
    @log.performance_log
    def slow_function():
        """模拟耗时操作"""
        time.sleep(random.uniform(0.1, 0.5))
        return "完成"
    
    @log.performance_log
    def fast_function():
        """模拟快速操作"""
        return "快速完成"
    
    @log.performance_log
    def error_function():
        """模拟出错函数"""
        raise ValueError("模拟错误")
    
    # 执行函数
    for i in range(3):
        slow_function()
        fast_function()
    
    try:
        error_function()
    except:
        pass


# 示例3：JSON格式日志（用于ELK等日志系统）
def demo_json_logging():
    """JSON格式日志示例"""
    # log = get_logger(
    #     log_file="json_app",
    #     level="INFO",
    #     json_format=True,
    #     serialize=True
    # )
    log = get_logger(
        log_file="json_app",
        level="INFO",
        json_format=False,
        serialize=True
    )
    
    # JSON格式的日志
    log.info("用户登录", user_id=456, status="success", timestamp=datetime.now().isoformat())
    # {
    #     "text": "用户登录\n",
    #     "record": {
    #         "elapsed": {
    #             "repr": "0:00:00.017292",
    #             "seconds": 0.017292
    #         },
    #         "exception": null,
    #         "extra": {
    #             "app": "json_app",
    #             "user_id": 456,
    #             "status": "success",
    #             "timestamp": "2025-12-23T11:24:18.659447"
    #         },
    #         "file": {
    #             "name": "logurus.py",
    #             "path": "D:\\works\\demo\\universal\\utils\\logurus.py"
    #         },
    #         "function": "demo_json_logging",
    #         "level": {
    #             "icon": "ℹ️",
    #             "name": "INFO",
    #             "no": 20
    #         },
    #         "line": 328,
    #         "message": "用户登录",
    #         "module": "logurus",
    #         "name": "__main__",
    #         "process": {
    #             "id": 17764,
    #             "name": "MainProcess"
    #         },
    #         "thread": {
    #             "id": 12820,
    #             "name": "MainThread"
    #         },
    #         "time": {
    #             "repr": "2025-12-23 11:24:18.659447+08:00",
    #             "timestamp": 1766460258.659447
    #         }
    #     }
    # }

    log.error("数据库错误",  error_code="DB_001",  query="SELECT * FROM users", database="production")
    # {
    #     "text": "数据库错误\n",
    #     "record": {
    #         "elapsed": {
    #             "repr": "0:00:00.018295",
    #             "seconds": 0.018295
    #         },
    #         "exception": null,
    #         "extra": {
    #             "app": "json_app",
    #             "error_code": "DB_001",
    #             "query": "SELECT * FROM users",
    #             "database": "production"
    #         },
    #         "file": {
    #             "name": "logurus.py",
    #             "path": "D:\\works\\demo\\universal\\utils\\logurus.py"
    #         },
    #         "function": "demo_json_logging",
    #         "level": {
    #             "icon": "❌",
    #             "name": "ERROR",
    #             "no": 40
    #         },
    #         "line": 329,
    #         "message": "数据库错误",
    #         "module": "logurus",
    #         "name": "__main__",
    #         "process": {
    #             "id": 17764,
    #             "name": "MainProcess"
    #         },
    #         "thread": {
    #             "id": 12820,
    #             "name": "MainThread"
    #         },
    #         "time": {
    #             "repr": "2025-12-23 11:24:18.660450+08:00",
    #             "timestamp": 1766460258.66045
    #         }
    #     }
    # }


# 示例4：业务逻辑中使用
class UserService:
    """用户服务示例"""
    
    def __init__(self):
        self.log = get_logger(log_file="UserService")
        self.users = {}
    
    def create_user(self, username: str, email: str):
        """创建用户"""
        self.log.info("开始创建用户", username=username, email=email)
        
        if username in self.users:
            self.log.warning("用户已存在", username=username)
            return False
        
        try:
            # 模拟创建用户
            self.users[username] = {
                "email": email,
                "created_at": datetime.now()
            }
            
            self.log.success("用户创建成功", username=username, user_count=len(self.users))
            return True
        except Exception as e:
            self.log.exception_with_context(
                "创建用户失败",
                exception=e,
                username=username,
                email=email
            )
            return False
    
    def get_user(self, username: str):
        """获取用户"""
        with self.log.contextualize(operation="get_user", username=username):
            self.log.info("查询用户")
            
            if username not in self.users:
                self.log.warning("用户不存在")
                return None
            
            user = self.users[username]
            self.log.info("用户查询成功", email=user["email"], created_at=user["created_at"].isoformat())
            return user


# 示例5：异步应用中使用
import asyncio
def demo_async_logging():
    """异步日志示例"""
    log = get_logger(log_file="async_app", level="DEBUG")
    
    async def async_task(task_id: int):
        """异步任务"""
        log.info(f"开始任务 {task_id}", task_id=task_id)
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        if random.random() < 0.2:
            log.error(f"任务 {task_id} 失败", task_id=task_id)
            raise Exception(f"Task {task_id} failed")
        
        log.success(f"任务 {task_id} 完成", task_id=task_id)
        return f"result_{task_id}"
    
    async def main():
        """主异步函数"""
        log.info("开始异步任务处理")
        
        tasks = [async_task(i) for i in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        success_count = sum(1 for r in results if not isinstance(r, Exception))
        log.info("任务处理完成", total_tasks=len(tasks), success_count=success_count, failure_count=len(tasks) - success_count)
    
    # 运行异步示例
    asyncio.run(main())


# 示例6：配置示例
def demo_configuration():
    """不同配置示例"""
    
    # 开发环境配置
    dev_logger = setup_logging(
        log_file="dev_app",
        level="DEBUG",
        console_output=True,
        file_output=False,
        json_format=False
    )
    
    # 生产环境配置
    prod_logger = setup_logging(
        log_file="prod_app",
        level="INFO",
        console_output=False,
        file_output=True,
        json_format=True,
        rotation="100 MB",
        retention="90 days",
        compression="zip"
    )
    
    # 测试环境配置
    test_logger = setup_logging(
        log_file="test_app",
        level="WARNING",
        console_output=True,
        file_output=True,
        log_dir="test_logs",
        rotation="1 day"
    )


if __name__ == "__main__":
    print("=" * 50)
    print("Loguru 封装使用示例")
    print("=" * 50)
    
    # # 运行示例
    # print("\n1. 基本使用示例:")
    # demo_basic_usage()
    
    # print("\n2. 性能监控示例:")
    # demo_performance_monitoring()
    
    # print("\n3. JSON格式日志示例:")
    # demo_json_logging()
    
    # print("\n4. 业务逻辑示例:")
    # user_service = UserService()
    # user_service.create_user("alice", "alice@example.com")
    # user_service.create_user("bob", "bob@example.com")
    # user_service.get_user("alice")
    # user_service.get_user("charlie")
    
    # print("\n5. 异步示例:")
    # demo_async_logging()
    
    # print("\n所有示例完成！请查看 logs/ 目录下的日志文件")