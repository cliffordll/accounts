"""
demo.py
使用示例
"""

import time
import random
from datetime import datetime
from loguros import EnhancedLogger, get_logger, setup_logging, LogLevel, LogFormat

class DemoService:
    """演示服务类"""
    def __init__(self):
        # self.logger = get_logger(app_name="DemoService", config={'serialize': True})
        self.logger = get_logger(app_name="DemoService", config={'serialize': False})
        self.data = {}
    
    # @logger.with_context(service="DemoService", version="1.0")    # 报错
    @EnhancedLogger.with_context(service="DemoService", version="1.0")
    def create_item(self, item_id: str, value: str):
        """创建项目"""
        self.logger.info("开始创建项目", item_id=item_id, value=value)
        
        if item_id in self.data:
            self.logger.warning("项目已存在", item_id=item_id)
            return False
        
        try:
            # 模拟业务逻辑
            self.data[item_id] = {
                'value': value,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            # 记录业务事件（序列化）
            self.logger.log_business_event(
                event_type="data",
                event_name="item_created",
                user_id="user_123",
                success=True,
                details={"item_id": item_id, "value": value}
            )
            
            self.logger.success("项目创建成功", item_id=item_id, total_items=len(self.data))
            return True
            
        except Exception as e:
            self.logger.exception("创建项目失败", exc_info=e)
            return False
    
    # @logger.performance_monitor("查询项目")       # 报错
    @EnhancedLogger.performance_monitor('查询项目')
    def get_item(self, item_id: str):
        """获取项目（带性能监控）"""
        self.logger.info("查询项目", item_id=item_id)
        
        # 模拟延迟
        time.sleep(random.uniform(0.01, 0.05))
        
        if item_id not in self.data:
            self.logger.warning("项目不存在", item_id=item_id)
            return None
        
        item = self.data[item_id]
        self.logger.info("项目查询成功", item_id=item_id, created_at=item['created_at'].isoformat())
        return item

# 1. 
def demo_basic_logging():
    """基础日志演示"""
    # config = {
    #     "format_type": LogFormat.JSON
    # }
    config = {
        'serialize': True
    }
    logger = get_logger(app_name="BasicDemo", config=config)
    
    print("=" * 60)
    print("1. 基础日志演示")
    print("=" * 60)
    
    # 不同级别日志
    logger.trace("这是一条TRACE日志")  # 通常不会显示，除非级别设为TRACE
    logger.debug("这是一条DEBUG日志")
    logger.info("这是一条INFO日志")
    logger.success("这是一条SUCCESS日志")
    logger.warning("这是一条WARNING日志")
    logger.error("这是一条ERROR日志")
    logger.critical("这是一条CRITICAL日志")
    
    # 结构化日志（需要开启 serialize）
    logger.info("用户登录", user_id=123, username="alice", ip="192.168.1.100", user_agent="Mozilla/5.0")
    logger.info("用户登录", user_id=1234, username="alice4", ip="192.168.1.104", user_agent="Mozilla/5.4")
    
    # # 异常记录
    # try:
    #     result = 1 / 0
    # except Exception as e:
    #     logger.exception("计算发生错误", exc_info=e)
    
    # 使用上下文管理器
    with logger.context(request_id="req_123", session_id="sess_456"):
        logger.info("处理请求")
        logger.info("请求处理完成")

# 2. 
def demo_advanced_features():
    """高级功能演示"""
    logger = get_logger(app_name="AdvancedDemo")
    
    print("\n" + "=" * 60)
    print("2. 高级功能演示")
    print("=" * 60)
    
    # HTTP请求日志
    logger.log_http_request(
        method="GET",
        url="/api/users",
        status_code=200,
        duration=0.125,
        client_ip="192.168.1.100",
        user_agent="Mozilla/5.0"
    )
    
    # 数据库查询日志
    logger.log_database_query(
        query="SELECT * FROM users WHERE status = 'active'",
        duration=0.045,
        success=True,
        rows_affected=150
    )
    
    # 错误查询
    logger.log_database_query(
        query="UPDATE users SET email = NULL WHERE id = 1",
        duration=0.012,
        success=False,
        error="NOT NULL constraint failed"
    )
    
    # 业务事件
    logger.log_business_event(
        event_type="order",
        event_name="order_created",
        user_id="user_789",
        success=True,
        details={
            "order_id": "ORD_001",
            "amount": 299.99,
            "items": ["item1", "item2"]
        }
    )

# 3. 
def demo_performance_monitoring():
    """性能监控演示"""
    logger = get_logger(app_name="PerformanceDemo")
    
    print("\n" + "=" * 60)
    print("3. 性能监控演示")
    print("=" * 60)
    
    # 使用装饰器
    @logger.performance_monitor("复杂计算")
    def complex_calculation():
        """模拟复杂计算"""
        time.sleep(random.uniform(0.1, 0.3))
        return random.randint(1, 100)
    
    @logger.performance_monitor("数据处理")
    def data_processing(data_size: int):
        """模拟数据处理"""
        time.sleep(data_size * 0.001)
        return [i * 2 for i in range(data_size)]
    
    @logger.with_context(operation_batch="batch_001")
    def batch_operations():
        """批量操作"""
        logger.info("开始批量操作")
        
        results = []
        for i in range(5):
            with logger.context(operation_index=i):
                result = complex_calculation()
                results.append(result)
                logger.info(f"第{i+1}次计算完成", result=result)
        
        processed = data_processing(100)
        logger.info("数据处理完成", processed_count=len(processed))
        
        return results
    
    # 执行演示
    batch_operations()

# 4.
def demo_service_integration():
    """服务集成演示"""
    print("\n" + "=" * 60)
    print("4. 服务集成演示")
    print("=" * 60)
    
    service = DemoService()
    
    # 创建项目
    service.create_item("item_001", "测试值1")
    service.create_item("item_002", "测试值2")
    
    # 重复创建（会触发警告）
    service.create_item("item_001", "测试值3")
    
    # 查询项目
    item = service.get_item("item_001")
    # print(f"查询结果: {item}")
    
    # 查询不存在的项目
    item = service.get_item("item_999")
    # print(f"查询不存在项目: {item}")

# 5.
def demo_json_logging():
    """JSON格式日志演示"""
    print("\n" + "=" * 60)
    print("5. JSON格式日志演示")
    print("=" * 60)
    
    # 创建JSON格式的logger
    json_logger = EnhancedLogger(
        app_name="JsonApp",
        log_dir="json_logs",
        level=LogLevel.DEBUG,
        format_type=LogFormat.JSON
    )
    
    # JSON格式的日志会自动序列化
    json_logger.info("JSON格式日志示例",
                     user={"id": 123, "name": "Bob"},
                     action="login",
                     timestamp=datetime.now().isoformat(),
                     metrics={"response_time": 145, "memory_usage": "85MB"})
    
    json_logger.error("JSON错误日志",
                      error_code="AUTH_001",
                      error_message="认证失败",
                      details={"attempts": 3, "last_attempt": "2024-01-01T10:00:00"})

# 6.
def demo_error_scenarios():
    """错误场景演示"""
    logger = get_logger(app_name="ErrorDemo")
    
    print("\n" + "=" * 60)
    print("6. 错误场景演示")
    print("=" * 60)
    
    # 模拟不同类型的错误
    def divide_numbers(a, b):
        return a / b
    
    def access_list_element(lst, index):
        return lst[index]
    
    def parse_json(json_str):
        import json as json_module
        return json_module.loads(json_str)
    
    # 除零错误
    try:
        result = divide_numbers(10, 0)
    except Exception as e:
        logger.exception("除零错误", exc_info=e)
    
    # # 索引错误
    # try:
    #     result = access_list_element([1, 2, 3], 5)
    # except Exception as e:
    #     logger.exception("索引错误", exc_info=e)
    
    # # JSON解析错误
    # try:
    #     result = parse_json("{invalid json}")
    # except Exception as e:
    #     logger.exception("JSON解析错误", exc_info=e)
    
    # # 自定义异常
    # class CustomError(Exception):
    #     pass
    
    # try:
    #     raise CustomError("这是一个自定义错误")
    # except Exception as e:
    #     logger.exception("自定义错误", exc_info=e)

# 7.
# 示例5：异步应用中使用
import asyncio
def demo_async_logging():
    """异步日志示例"""
    logger = get_logger(app_name="async_app")

    print("\n" + "=" * 60)
    print("7. 异步应用中使用")
    print("=" * 60)
    
    async def async_task(task_id: int):
        """异步任务"""
        logger.info(f"开始任务 {task_id}", task_id=task_id)
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        if random.random() < 0.2:
            logger.error(f"任务 {task_id} 失败", task_id=task_id)
            raise Exception(f"Task {task_id} failed")
        
        logger.success(f"任务 {task_id} 完成", task_id=task_id)
        return f"result_{task_id}"
    
    async def main():
        """主异步函数"""
        logger.info("开始异步任务处理")
        
        tasks = [async_task(i) for i in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        success_count = sum(1 for r in results if not isinstance(r, Exception))
        logger.info("任务处理完成", total_tasks=len(tasks), success_count=success_count, failure_count=len(tasks) - success_count)
    
    # 运行异步示例
    asyncio.run(main())

# 8.
def demo_configuration():
    """不同配置示例"""
    
    # 开发环境配置
    dev_logger = setup_logging(
        app_name="dev_app",
        level="DEBUG",
        console_output=True,
        file_output=False,
        json_format=False
    )
    
    # 生产环境配置
    prod_logger = setup_logging(
        app_name="prod_app",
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
        app_name="test_app",
        level="WARNING",
        console_output=True,
        file_output=True,
        log_dir="test_logs",
        rotation="1 day"
    )

if __name__ == "__main__":
    print("Loguru 封装实例演示")
    print("=" * 60)
    
    # # 运行所有演示
    # # 1.
    # demo_basic_logging()
    # # 2.
    # demo_advanced_features()
    # # 3.
    # demo_performance_monitoring()
    # 4. 
    demo_service_integration()
    # # 5.
    # demo_json_logging()
    # # 6.
    # demo_error_scenarios()
    # # 7. 
    # demo_async_logging()
    # # 8.
    # demo_configuration()
    
    # print("\n" + "=" * 60)
    # print("所有演示完成！")
    # print("请查看以下目录的日志文件：")
    # print("1. logs/ - 文本格式日志")
    # print("2. json_logs/ - JSON格式日志")
    # print("=" * 60)