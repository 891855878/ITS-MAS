# 创建api路由
import os
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
import shutil
import aiofiles
from fastapi import APIRouter, UploadFile,HTTPException
from fastapi.concurrency import run_in_threadpool

from backend.knowledge.config.settings import settings
from backend.knowledge.services.ingestion.ingestion_processor import IngestionProcessor
from backend.knowledge.schemas.schema import UpdataResponse,QueryResponse,QUeryRequest
from backend.knowledge.services.query_service import QueryService
from backend.knowledge.services.retrieval_service import RetrievalService


router = APIRouter()
ingestion_processor = IngestionProcessor()
query_service = QueryService()
retrieval_service = RetrievalService()

@router.post("/upload",response_model=UpdataResponse, summary="知识库文件上传")
async  def updata_knowledge(file: UploadFile):
  try:
    temp_file_path = os.path.join(settings.TEMP_FILES_DIR, file.filename)
    if not os.path.exists(settings.TEMP_FILES_DIR):
      os.makedirs(settings.TEMP_FILES_DIR, exist_ok=True)
    file_suffix = file.filename.split(".")[-1]
    async with aiofiles.tempfile.NamedTemporaryFile(delete=False, suffix=file_suffix) as temp_file:
      # 将文件的读写操作 改为异步操作
      while cotent:= await file.read(1024*1024):
        await temp_file.write(cotent)
    shutil.move(temp_file.name, temp_file_path)
    chunks_added = await run_in_threadpool(ingestion_processor.ingest_file, temp_file_path)
    if chunks_added == 0:
      # 可能是存在重复数据
      return UpdataResponse(
        status="success",
        message="文档上传向量数据库成功,但无新增数据",
        file_name=file.filename,
        chunks_added=chunks_added
      )
    return UpdataResponse(
      status="success",
      message="文档上传向量数据库成功",
      file_name=file.filename,
      chunks_added=chunks_added
    )
  except Exception as e:
    logger.error(f"上传文件失败,原因:{str(e)}")
    raise HTTPException(status_code=500, detail= f"上传文件失败,原因:{str(e)}")
  finally:
    if temp_file.name and os.path.exists(temp_file.name):
      os.remove(temp_file.name)
      logger.info(f"临时文件已删除,{temp_file.name}")
    if temp_file_path and os.path.exists(temp_file_path):
      os.remove(temp_file_path)
      logger.info(f"临时文件已删除,{temp_file_path}")


@router.post("/query",response_model=QueryResponse, summary="知识库查询")
def query(request: QUeryRequest):
  try:
    # 1.判断用户问题是否存在
    if not request.question:
      raise HTTPException(status_code=400, detail="查询问题不存在")

    # 2. 根据用户问题查询文档方法
    retrieval_result = retrieval_service.retrieval(request.question)
    # 3. 根据用户问题查询返回结果
    answer = query_service.generate_answer(request.question, retrieval_result)

    return QueryResponse(
      question=request.question,
      answer=answer
    )
  except Exception as e:
    logger.error(f"知识向量库查询失败,原因:{str(e)}")
    raise HTTPException(status_code=500, detail= f"知识向量库查询服务失败")
