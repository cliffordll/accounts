"""
logurus.py
增强版 Loguru 日志封装
"""

import sys
import os
import json
import traceback
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, Union, Callable, TypeVar, cast
from functools import wraps
from contextlib import contextmanager
from enum import Enum
import inspect

from loguru import logger

# 类型变量
T = TypeVar('T')
F = TypeVar('F', bound=Callable[..., Any])

class LogLevel(str, Enum):
    """日志级别枚举"""
    TRACE = "TRACE"
    DEBUG = "DEBUG"
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class LogFormat(str, Enum):
    """日志格式枚举"""
    TEXT = "text"
    JSON = "json"
    SIMPLE = "simple"

class EnhancedLogger:
    """增强版日志记录器"""
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    """
        初始化日志记录器
        
        Args:
            name: 应用/模块名称
            log_dir: 日志目录
            level: 日志级别
            console_output: 是否输出到控制台
            file_output: 是否输出到文件
            json_format: 是否使用JSON格式
            rotation: 日志轮转条件 [1 KB、MB| "00:00",  # 每天午夜切割| "1 hour、min",  # 每小时切割一次]
            retention: 日志保留时间
            compression: 日志压缩格式
            serialize: 是否序列化为JSON
        """
    def __init__(
        self,
        app_name: str = "Application",
        log_dir: str = "logs",
        level: Union[str, LogLevel] = LogLevel.INFO,
        console_enable: bool = True,
        file_enable: bool = True,
        format_type: Union[str, LogFormat] = LogFormat.TEXT,
        rotation: Optional[str] = "1 MB",
        retention: Union[str, int] = "30 days",
        compression: Optional[str] = "zip",
        enqueue: bool = True,  # 多进程安全
        backtrace: bool = True,
        diagnose: bool = True,
        catch: bool = True,
        serialize: bool = False
    ):
        """初始化日志记录器"""
        if self._initialized:
            return
        
        self.app_name = app_name.lower()
        self.log_dir = Path(log_dir)
        self.level = LogLevel(level) if isinstance(level, str) else level
        self.format_type = LogFormat(format_type) if isinstance(format_type, str) else format_type
        
        # 配置参数
        # self.config = {
        #     'rotation': rotation,
        #     'retention': retention,
        #     'compression': compression,
        #     'enqueue': enqueue,
        #     'backtrace': backtrace,
        #     'diagnose': diagnose,
        #     'catch_exceptions': catch_exceptions
        # }
        self.config = {
            'rotation': rotation,
            'retention': retention,
            'compression': compression,
            'enqueue': enqueue,
            'backtrace': backtrace,
            'diagnose': diagnose,
            'catch': catch,
            'serialize': serialize
        }
        
        # 移除默认处理器
        logger.remove()
        
        # 设置全局额外字段（开启序列化的时候起作用）
        logger.configure(extra={
            'app': app_name,
            'pid': os.getpid()
        })
        
        # 添加处理器
        if console_enable:
            self._add_console_handler()
        
        if file_enable:
            self._add_file_handlers()
        
        # 绑定日志方法
        self._bind_methods()
        
        # 配置异常捕获（全局）
        if catch:
            self._setup_exception_catching()
        
        self._initialized = True
    
    def _get_format_string(self, use_color: bool = False) -> str:
        """获取格式字符串"""
        if self.format_type == LogFormat.JSON:
            return "{message}"
        elif self.format_type == LogFormat.SIMPLE:
            if use_color:
                return "<level>{level: <8}</level> | <cyan>{name}</cyan>: <level>{message}</level>"
            return "{level: <8} | {name}: {message}"
        else:  # TEXT
            if use_color:
                return (
                    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                    "<level>{level: <8}</level> | "
                    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                    "<level>{message}</level>"
                )
            return (
                "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
                "{level: <8} | "
                "{name}:{function}:{line} | "
                "{message}"
            )
    
    def _add_console_handler(self):
        """添加控制台处理器"""
        format_str = self._get_format_string(use_color=True)
        
        logger.add(
            sys.stderr,
            format=format_str,
            level=self.level.value,
            colorize=True,
            **{k: v for k, v in self.config.items() if k in ['backtrace', 'diagnose', 'serialize']}
        )
    
    def _add_file_handlers(self):
        """添加文件处理器"""
        # 创建日志目录
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        format_str = self._get_format_string(use_color=False)
        
        # # 按级别分文件
        # levels = ['INFO', 'WARNING', 'ERROR', 'CRITICAL']
        # for level in levels:
        #     logger.add(
        #         self.log_dir / f"{self.app_name}_{level.lower()}.log",
        #         format=format_str,
        #         level=level,
        #         filter=lambda record: record["level"].name == level,
        #         **self.config
        #     )
        
        # 全部日志
        logger.add(
            self.log_dir / f"{self.app_name}_all.log",
            format=format_str,
            level=self.level.value,
            **self.config
        )
        
        # DEBUG日志单独文件（如果级别是DEBUG）
        if self.level == LogLevel.DEBUG:
            logger.add(
                self.log_dir / f"{self.app_name}_debug.log",
                format=format_str,
                level="DEBUG",
                **self.config
            )
    
    def _bind_methods(self):
        """绑定日志方法"""
        # 标准方法
        self.trace = logger.trace
        self.debug = logger.debug
        self.info = logger.info
        self.success = logger.success
        self.warning = logger.warning
        self.error = logger.error
        self.critical = logger.critical
        self.exception = logger.exception
        self.log = logger.log
        self.catch = logger.catch
        
        # 自定义方法
        self._log = logger
    
    def _setup_exception_catching(self):
        """设置全局异常捕获"""
        def exception_handler(exception_type, exception_value, exception_traceback):
            """全局异常处理器"""
            if issubclass(exception_type, KeyboardInterrupt):
                # 不处理键盘中断
                sys.__excepthook__(exception_type, exception_value, exception_traceback)
                return
            
            logger.opt(exception=(exception_type, exception_value, exception_traceback)).critical(
                f"未捕获的异常: {exception_type.__name__}"
            )
        
        sys.excepthook = exception_handler
    
    def get_logger(self):
        """获取底层logger实例"""
        return logger
    
    # ==================== 高级功能 ====================
    @classmethod
    # def with_context(self, **context):
    def with_context(cls, **context):
        """添加上下文信息（装饰器）"""
        def decorator(func: F) -> F:
            @wraps(func)
            def wrapper(*args, **kwargs):
                with logger.contextualize(**context):
                    return func(*args, **kwargs)
            return cast(F, wrapper)
        return decorator
    
    @contextmanager
    def context(self, **context_vars):
        """上下文管理器添加上下文"""
        with logger.contextualize(**context_vars) as ctx:
            yield ctx
    
    def bind(self, **kwargs):
        """绑定额外字段"""
        return logger.bind(**kwargs)
    
    def patch(self, record):
        """自定义记录修改"""
        # 添加调用栈信息
        frame = inspect.currentframe().f_back.f_back
        if frame:
            record["extra"]["caller"] = f"{frame.f_code.co_filename}:{frame.f_lineno}"
        return True
    
    def log_structured(self, level: str, message: str, **fields):
        """记录结构化日志"""
        logger.bind(**fields).log(level, message)
    
    @classmethod
    # def performance_monitor(self, name: Optional[str] = None):
    def performance_monitor(cls, name: Optional[str] = None):
        """性能监控装饰器"""
        def decorator(func: F) -> F:
            @wraps(func)
            def wrapper(*args, **kwargs):
                import time
                start_time = time.perf_counter()
                
                try:
                    result = func(*args, **kwargs)
                    end_time = time.perf_counter()
                    duration = end_time - start_time
                    
                    # operation_name = name or func.__name__
                    operation_name = func.__name__
                    # self.info(
                    #     f"性能监控 - {operation_name} 执行成功",
                    #     operation=operation_name,
                    #     duration_ms=round(duration * 1000, 2)
                    # )
                    logger.info(f"Function:{operation_name} executed:{duration:.3f}s successfully")

                    return result
                except Exception as e:
                    end_time = time.perf_counter()
                    duration = end_time - start_time
                    
                    # operation_name = name or func.__name__
                    operation_name = func.__name__
                    # self.error(
                    #     f"性能监控 - {operation_name} 执行失败",
                    #     operation=operation_name,
                    #     duration_ms=round(duration * 1000, 2),
                    #     error=str(e)
                    # )
                    self.exception(f"Function:{operation_name} executed:{duration:.3f}s failed")
                    raise
            
            return cast(F, wrapper)
        return decorator
    
    def log_http_request(
        self,
        method: str,
        url: str,
        status_code: int,
        duration: float,
        client_ip: Optional[str] = None,
        user_agent: Optional[str] = None,
        **extra
    ):
        """记录HTTP请求日志"""
        level = "ERROR" if status_code >= 500 else "WARNING" if status_code >= 400 else "INFO"
        
        self.log_structured(
            level,
            f"HTTP {method} {url} - {status_code}",
            http_method=method,
            http_url=url,
            http_status=status_code,
            duration_ms=round(duration * 1000, 2),
            client_ip=client_ip,
            user_agent=user_agent,
            **extra
        )
    
    def log_database_query(
        self,
        query: str,
        duration: float,
        success: bool = True,
        rows_affected: Optional[int] = None,
        error: Optional[str] = None,
        **extra
    ):
        """记录数据库查询日志"""
        level = "ERROR" if not success else "INFO"
        
        self.log_structured(
            level,
            f"数据库查询 - {'成功' if success else '失败'}",
            db_query=query[:200] + ("..." if len(query) > 200 else ""),  # 截断长查询
            db_duration_ms=round(duration * 1000, 2),
            db_success=success,
            db_rows_affected=rows_affected,
            db_error=error,
            **extra
        )
    
    def log_business_event(
        self,
        event_type: str,
        event_name: str,
        user_id: Optional[str] = None,
        success: bool = True,
        details: Optional[Dict] = None,
        **extra
    ):
        """记录业务事件"""
        level = "ERROR" if not success else "INFO"
        
        log_data = {
            "event_type": event_type,
            "event_name": event_name,
            "user_id": user_id,
            "success": success,
            "details": details or {},
            **extra
        }
        
        self.log_structured(
            level,
            f"业务事件 - {event_type}:{event_name} - {'成功' if success else '失败'}",
            **log_data
        )
    
    def set_level(self, level: Union[str, LogLevel]):
        """动态设置日志级别"""
        if isinstance(level, str):
            level = LogLevel(level.upper())
        
        self.level = level
        
        # 重新配置logger（简化处理）
        logger.remove()
        # 重新添加处理器...（实际实现需要保存原有配置）
        # 这里简化处理，实际使用时需要完整实现
    
    def get_log_file_paths(self) -> Dict[str, Path]:
        """获取日志文件路径"""
        files = {}
        for level in ['INFO', 'WARNING', 'ERROR', 'CRITICAL', 'ALL', 'DEBUG']:
            file_path = self.log_dir / f"{self.app_name.lower()}_{level.lower()}.log"
            if file_path.exists():
                files[level] = file_path
        
        return files


# 全局实例获取函数
_global_logger: Optional[EnhancedLogger] = None

def get_logger(app_name: Optional[str] = None, config: Optional[Dict] = None) -> EnhancedLogger:
    """获取全局日志实例"""
    global _global_logger
    
    if _global_logger is None:
        print(f"get_logger app_name:{app_name} config:{config}")
        if config:
            _global_logger = EnhancedLogger(app_name=app_name, **config)
        else:
            # 从环境变量读取配置
            app_name = app_name or os.getenv('APP_NAME', 'MyApp')
            log_level = os.getenv('LOG_LEVEL', 'INFO')
            log_dir = os.getenv('LOG_DIR', './logs')

            _global_logger = EnhancedLogger(
                app_name=app_name,
                log_dir=log_dir,
                level=log_level,
                console_enable=os.getenv('LOG_CONSOLE', 'true').lower() == 'true',
                file_enable=os.getenv('LOG_FILE', 'true').lower() == 'true',
                format_type=os.getenv('LOG_FORMAT', 'text'),
                rotation=os.getenv('LOG_ROTATION', '10 MB'),
                retention=os.getenv('LOG_RETENTION', '30 days')
            )
    else:
        pass

    return _global_logger

def setup_logging(**kwargs):
    """快速设置日志"""
    return get_logger(config=kwargs)