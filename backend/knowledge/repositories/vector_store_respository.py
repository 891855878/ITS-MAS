import logging
import hashlib
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_chroma import Chroma
from backend.knowledge.config.settings import settings
from typing import List
from langchain_core.documents import Document

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStoreRepository:
  """
  向量库存储仓库
  """

  def __init__(self):
    self.embedding = OpenAIEmbeddings(
      model=settings.EMBEDDING_MODEL,
      openai_api_key=settings.API_KEY,
      openai_api_base=settings.BASE_URL,
    )
    self.vector_store = Chroma(
      persist_directory=settings.VECTOR_STORE_PATH,
      collection_name="its_knowledge",
      embedding_function=self.embedding
    )

  def _generate_chunk_id(self, doc):
    """
    为 chunk 生成唯一 ID
    规则：
    source + page_content → sha256

    同文件相同内容：
        不重复入库

    不同文件相同内容：
        可以保留
    """
    source = doc.metadata.get("source", "")
    content = source + doc.page_content
    return hashlib.sha256(
      content.encode("utf-8")
    ).hexdigest()

  def add_documents(self, documents: list, batch_size: int = 16) -> int:
    """
    将切片后的列表添加到向量数据库
    Args:
      documents: 切片后的向量文档
      batch_size: 批次大小

    Returns: 添加成功的chunks数量

    """
    try:
      total_documents_nums = len(documents)
      document_added_nums = 0

      for i in range(0, total_documents_nums, batch_size):
        # 当前批次
        batch_documents = documents[i:i + batch_size]
        # 生成当前批次 chunk id
        batch_ids = [self._generate_chunk_id(doc) for doc in batch_documents]
        # 查询 Chroma 中是否已存在
        result = self.vector_store.get(ids=batch_ids)
        exist_ids = set(result["ids"])
        # 过滤未上传过的数据
        new_documents = []
        new_ids = []
        for doc, chunk_id in zip(batch_documents,batch_ids):
          if chunk_id not in exist_ids:
            new_documents.append(doc)
            new_ids.append(chunk_id)
        # 上传新数据
        if new_documents:
          self.vector_store.add_documents(documents=new_documents,ids=new_ids)
          document_added_nums += len(new_documents)
        logger.info(f"已添加向量数量: "f"{document_added_nums}/"f"{total_documents_nums}")

      return document_added_nums
    except Exception as e:
      raise e


  def embed_document(self, text:str) -> List[float]:
    return self.embedding.embed_query(text)

  def embed_documents(self, texts: List[str]) -> List[List[float]]:
    return self.embedding.embed_documents(texts)

  def search_similar_with_score(self, user_question: str, top_k: int = 5) -> List[tuple[Document, float]]:
    return self.vector_store.similarity_search_with_score(user_question, k=top_k)



