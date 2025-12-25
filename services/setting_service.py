import yaml

from utils.logger import basic_logger

class SettingService():
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, settin_path: str='configs/settings.yaml'):
        if self._initialized:
            return
        self.logger = basic_logger()

        # SettingService._data = None
        # SettingService.logger = get_logger()
        self._data = None
        # self.logger = get_logger()

        try:
            with open(settin_path, 'r', encoding='utf-8') as file:
                data = yaml.load(file, Loader=yaml.FullLoader)

                # logger.info(data)
                self.logger.info(data)
                SettingService._data = data
        except yaml.YAMLError as exc:
            # print(f"SettingService.YAML parsing error: {str(exc)}")
            
            # logger.error(f"YAML parsing error: {str(exc)}")
            self.logger.error(f"YAML parsing error: {str(exc)}")

        self._initialized = True
    
    @classmethod
    def get(cls, _key: str):
        # print("################", cls._data)
        return cls._data.get(_key, None) # type: ignore