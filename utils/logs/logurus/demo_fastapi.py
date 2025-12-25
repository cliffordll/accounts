"""
web.py
Web 框架集成示例
"""

from loguros import get_logger
import time

import uvicorn
from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse

app = FastAPI(title="FastAPI Demo")

logger = get_logger(app_name="FastAPIApp", config={'serialize': True})

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """请求日志中间件"""
    start_time = time.time()
    request_id = request.headers.get('X-Request-ID', 'unknown')
    
    logger.info("请求开始",
                method=request.method,
                path=request.url.path,
                request_id=request_id,
                client_ip=request.client.host)
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        
        logger.log_http_request(
            method=request.method,
            url=str(request.url),
            status_code=response.status_code,
            duration=duration,
            client_ip=request.client.host,
            user_agent=request.headers.get('user-agent'),
            request_id=request_id
        )
        return response
    except Exception as e:
        duration = time.time() - start_time
        logger.exception("请求处理异常",
                        exc_info=e,
                        path=request.url.path,
                        method=request.method,
                        duration_ms=round(duration * 1000, 2))
        raise

@app.get("/api/health")
async def health_check():
    """健康检查"""
    logger.info("健康检查")
    return {"status": "healthy", "timestamp": time.time()}

@app.get("/api/users")
async def get_users(page: int = 1, limit: int = 10):
    """获取用户列表"""
    logger.info("分页查询用户", page=page, limit=limit)
    
    users = [{"id": i, "name": f"user_{i}"} 
            for i in range((page-1)*limit, page*limit)]
    
    return {
        "users": users,
        "page": page,
        "limit": limit,
        "total": 1000
    }

@app.get("/")
async def index():
	return {"message": "Hello World"}
	
if __name__ == "__main__":
    print("Flask应用已创建")
    print("访问 http://localhost:8000/api/users 查看日志效果")

    # uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    # 0.0.0.0 支持IP访问
    uvicorn.run(app, host="0.0.0.0", port=8000)