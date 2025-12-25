import logging.handlers
import sys
import os
import logging
from time import strftime
import threading

FLODER_ = './logs/'
LOGFILE_ = 'log'
"""
%(name)s        : 日志记录器的名称
%(levelno)s     : 打印日志级别的数值。
%(levelname)s   : 打印日志级别的名称。
%(pathname)s    : 打印当前执行程序的路径，其实就是sys.argv[0]。
%(filename)s    : 打印当前执行程序名。
%(funcName)s    : 打印日志的当前函数。
%(lineno)d      : 打印日志的当前行号。
%(asctime)s     : 打印日志的时间。
%(thread)d      : 打印线程ID。
%(threadName)s  : 打印线程名称。
%(process)d     : 打印进程ID。
%(processName)s : 打印线程名称。
%(module)s      : 打印模块名称。
%(message)s     : 打印日志信息。
"""
# FMT_ = '%(asctime)s %(levelname)8s | %(process)d %(name)s | %(filename)s:%(lineno)d %(message)s'
FMT_ = '%(asctime)s %(levelname)-8s | %(filename)s:%(lineno)d - %(message)s'
DATEFMT_ = '%Y-%m-%d %H:%M:%S'


# 配置文件输出
ENCODING_ = 'utf-8'
### 根据时间切割日志
# 定义默认日志切割的时间单位，比如 'S'（秒）、'M'（分）、'H'（小时）、'D'（天）等
WHEN_ = "D"
# 定义默认日志文件切割的时间间隔，例如当 when='H' 且 interval=1 时，表示每隔一个小时进行一次切割，并生成一个新的日志文件
INTERVAL_ = 1
# 定义默认保留旧日志文件的个数（如果超过这个数量，则会自动删除最早的日志文件），默认值为 0，表示不自动删除旧日志文件
BACKUPCOUNT_ = 0
### 根据大小切割日志
# 定义默认日志文件最大字节数(2M)
LOG_MAX_BYTES_ = 2 * 1024 * 1024
# LOG_MAX_BYTES_ = 1024
# 定义默认日志文件备份个数
BACKUPCOUNT_ = 5


class Loggings(object):
    __instance = None
    __instance_lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls.__instance:
            # 输出日志路径
            # PATH = os.path.abspath('.') + '/logs/'
            with Loggings.__instance_lock:
                cls.__instance = logging.getLogger()
                _formatter = logging.Formatter(fmt=FMT_, datefmt=DATEFMT_)
                
                _filename = '{0}{1}_{2}.log'.format(FLODER_, LOGFILE_, strftime("%Y-%m-%d"))
                print("################111111", _filename)
                _file_handler = logging.FileHandler(_filename, encoding=ENCODING_)
                _file_handler.setFormatter(_formatter)
                
                _console_handler = logging.StreamHandler(sys.stdout)
                _console_handler.setFormatter(_formatter)

                cls.__instance.addHandler(_file_handler)
                cls.__instance.addHandler(_console_handler)
                # 设置日志的默认级别
                cls.__instance.setLevel(logging.DEBUG)

        return cls.__instance


def init_logging():
    # 设置日志格式#和时间格式
    # ansi_format = '\033[95m%(levelname)s:\033[0m%(message)s'  # 95是深紫色背景文字，0是重置颜色
    # formatter = logging.Formatter(ansi_format)

    # 使用相对路径
    if not os.path.exists(FLODER_):
        os.makedirs(FLODER_)

    # Create a log format using Log Record attributes
    # 输出日志路径
    # PATH = os.path.abspath('.') + '/logs/'
    _logger = logging.getLogger()
    _formatter = logging.Formatter(fmt=FMT_, datefmt=DATEFMT_)
    
    # 拼接日志文件完整路径
    log_prefix = os.path.join(FLODER_, LOGFILE_)
    _filename = '{0}.log'.format(log_prefix)
    # _file_handler = logging.FileHandler(_filename, encoding=ENCODING_)
    
    ### 根据时间切割日志
    _file_handler = logging.handlers.TimedRotatingFileHandler(
                                            filename=_filename,
                                            when=WHEN_,
                                            interval=INTERVAL_,
                                            backupCount=BACKUPCOUNT_,
                                            encoding=ENCODING_)  # 创建 TimedRotatingFileHandler 实例，即将日志输出到文件的处理器
    
    # ### 根据大小切割日志
    # _file_handler = logging.handlers.RotatingFileHandler(
    #                                         filename=_filename,
    #                                         maxBytes=LOG_MAX_BYTES_,
    #                                         backupCount=BACKUPCOUNT_,
    #                                         encoding=ENCODING_)  # 创建 RotatingFileHandler 实例，即将日志输出到文件的处理器

    _console_handler = logging.StreamHandler(sys.stdout)

    _file_handler.setFormatter(_formatter)
    _console_handler.setFormatter(_formatter)

    _logger.addHandler(_file_handler)
    _logger.addHandler(_console_handler)
    # 设置日志的默认级别
    _logger.setLevel(logging.DEBUG)


if __name__ == "__main__":
    # # from utils.loggings import Loggings
    # my_logg = Loggings()
    
    # my_logg.debug("debug log")
    # my_logg.info("info log")
    # my_logg.warning("warning log")
    # my_logg.error("error log")
    # my_logg.critical("critical log")

    init_logging()
    logging.debug("debug log")
    logging.info("info log")
    logging.warning("warning log")
    logging.error("error log")
    logging.critical("critical log")