from fastapi import FastAPI
from backend.knowledge.api.routers import router
import uvicorn
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
def create_app() -> FastAPI:
  # 创建app实例
  app = FastAPI(title="Knowledge API")

  # 注册路由
  app.include_router(router)

  return app

if __name__ == '__main__':
  print("1.启动web服务器...")
  try:
    uvicorn.run(app=create_app(), host="127.0.0.1", port=8001)
    logger.info("2.启动web服务器成功......")
  except KeyboardInterrupt as e:
    logger.error(f"启动web服务器服务器失败,{str(e)}")
