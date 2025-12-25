"""
web.py
Web 框架集成示例
"""

from flask import Flask, request, g
from loguros import get_logger
import time

# Flask 集成
def create_flask_app():
    """创建Flask应用并集成日志"""
    app = Flask(__name__)
    logger = get_logger(app_name="FlaskApp")
    
    @app.before_request
    def before_request():
        """请求开始前记录"""
        g.start_time = time.time()
        g.request_id = request.headers.get('X-Request-ID', 'unknown')
        
        logger.info("请求开始",
                    method=request.method,
                    path=request.path,
                    request_id=g.request_id,
                    client_ip=request.remote_addr)
    
    @app.after_request
    def after_request(response):
        """请求结束后记录"""
        if hasattr(g, 'start_time'):
            duration = time.time() - g.start_time
            
            logger.log_http_request(
                method=request.method,
                url=request.path,
                status_code=response.status_code,
                duration=duration,
                client_ip=request.remote_addr,
                user_agent=request.user_agent.string,
                request_id=g.request_id
            )
        
        return response
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """全局异常处理"""
        logger.exception("未处理的异常",
                        exc_info=error,
                        path=request.path,
                        method=request.method)
        
        return {
            "error": "Internal Server Error",
            "message": str(error),
            "request_id": g.get('request_id', 'unknown')
        }, 500
    
    @app.route('/api/users', methods=['GET'])
    def get_users():
        """获取用户列表"""
        logger.info("获取用户列表", 
                   endpoint="/api/users",
                   user_count=100)
        
        # 模拟业务逻辑
        users = [{"id": i, "name": f"user_{i}"} for i in range(10)]
        
        return {"users": users, "count": len(users)}
    
    @app.route('/api/users/<int:user_id>', methods=['GET'])
    def get_user(user_id):
        """获取单个用户"""
        logger.info("获取用户详情", user_id=user_id)
        
        if user_id > 100:
            logger.warning("用户不存在", user_id=user_id)
            return {"error": "User not found"}, 404
        
        return {"id": user_id, "name": f"user_{user_id}", "email": f"user_{user_id}@example.com"}
    
    return app

if __name__ == "__main__":
    # 运行Flask应用
    flask_app = create_flask_app()
    
    print("Flask应用已创建")
    print("访问 http://localhost:5000/api/users 查看日志效果")
    
    # 取消下面一行的注释以运行应用
    flask_app.run(debug=True)