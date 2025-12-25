from utils.logs.logurus.loguros import get_logger

def basic_logger(app_name: str = 'log'):
    config = {
        'serialize': False
    }
    return get_logger(app_name=app_name, config=config)