import logging

import jieba
import time


from typing import List, Dict, Any
from langchain_core.documents import Document
from sklearn.metrics.pairwise import cosine_similarity
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.knowledge.repositories.vector_store_respository import  VectorStoreRepository
from backend.knowledge.utils.markdown_utils import MarkDownUtils
from backend.knowledge.config.settings import settings
from backend.knowledge.services.ingestion.ingestion_processor import IngestionProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RetrievalService:

  def __init__(self):
    self.chrome_vector_store = VectorStoreRepository()
    self.ingestion_processor = IngestionProcessor()

  def rough_rank_by_keywords(self, user_question: str, mds_title_metadata: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    对文档列表进行粗略排序
    """
    if not user_question:
      return []
    ROUGH_WORD_RATIO = 0.7
    for md_metadata in mds_title_metadata:
      md_title = md_metadata["title"]
      if not md_title or not md_title.strip(): # 标题为空 跳过当前标题
        continue
      # 1. 首先进行字符级的分词，并进行得分计算
      user_question_char = set(user_question)
      md_title_char = set(md_title)
      # 这里计算注意力得分使用的jarcard公式 + le-6 避免出现分母为0的情况
      char_score = len(user_question_char & md_title_char) / (len(user_question_char | md_title_char) + 1e-6)
      # 2. 然后进行词级的分词，并进行得分计算
      user_question_word = jieba.lcut(user_question)
      md_title_word = jieba.lcut(md_title)
      word_score = len(set(user_question_word) & set(md_title_word)) / (len(set(user_question_word) | set(md_title_word)) + 1e-6)
      # 3. 计算最终得分
      final_score = char_score * (1 - ROUGH_WORD_RATIO) + word_score * ROUGH_WORD_RATIO
      md_metadata["rough_score"] = float(final_score)
    # 这里对计算出来的最终得分 进行排序 选取前50个documents进行返回
    return sorted(mds_title_metadata, key=lambda x: x["rough_score"], reverse=True)[:50]


  def fine_rank_by_semantic(self, user_question: str, rough_mds_metadata: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    对文档列表进行精确排序
    基于嵌入模型相似度检索
    Args:
      user_question: 用户提出的问题
      rough_mds_metadata: 经过粗排后的结果数据

    Returns:
      top-k的结果
    """
    if not user_question:
      return []
    # 计算用户问题的嵌入向量
    FINE_SCORE_RATIO = 0.8
    user_question_embedding = self.chrome_vector_store.embed_document(user_question)
    titles = [md_metadata["title"] for md_metadata in rough_mds_metadata]
    titles_embedding = self.chrome_vector_store.embed_documents(titles)
    fine_scores = cosine_similarity([user_question_embedding], titles_embedding).flatten()

    for md_metadata, fine_score in zip(rough_mds_metadata, fine_scores):
      fine_score = fine_score if fine_score > 0 else 0
      # 计算最终加权得分
      md_metadata["fine_score"] = float(fine_score)
      md_metadata["final_score"] = float(fine_score * FINE_SCORE_RATIO + md_metadata["rough_score"] * (1 - FINE_SCORE_RATIO))

    return sorted(rough_mds_metadata, key=lambda x: x["final_score"], reverse=True)[:5]



  def retrieval(self, user_question: str) -> List[Document]:
    """
    多路检索
    Args:
      user_question: 根据用户的问题进行检索

    Returns:
      检索出来的TOP-N的文档
    """
    # 1. 第一路检索(基于嵌入模型的向量检索)
    base_vector_search = self._search_base_vector(user_question)
    # 2. 第二路检索(基于jieba分词的精确匹配)
    base_title_search = self._search_base_title(user_question)
    # 3. 合并两路的文档列表
    total_documents = base_vector_search + base_title_search
    # 4. 对合并后的文档列表进行去重
    unique_documents = self._deduplicate(total_documents)
    # 5. 对去重后的文档列表重新打分排序
    sorted_documents = self._reranking(unique_documents, user_question)
    return sorted_documents


  def _search_base_vector(self, user_question: str) -> List[Document]:
    """
    使用向量检索
    """
    similar_with_score = self.chrome_vector_store.search_similar_with_score(user_question)
    return [doc for doc, _ in similar_with_score] # 这里的doc 其实是切分后的chunks

  def _search_base_title(self, user_question: str) -> List[Document]:
    """
    使用标题检索
    """
    # 1. 获取所有md文档的标题和path路径
    rough_mds_metadata = MarkDownUtils.collect_md_metadata(settings.CRAWL_OUTPUT_DIR)
    # 这里主要采用两种方式
    # 1. 采用用户问题与标题进行关键词匹配计算得分（jieba)
    rough_rank_documents = self.rough_rank_by_keywords(user_question, rough_mds_metadata)
    # 2. 采用用户问题与标题进行语义匹配计算得分
    fine_rank_documents = self.fine_rank_by_semantic(user_question, rough_rank_documents)
    # 3. 对生成后的文档列表，封装成document对象
    base_title_candidates = []
    for fine_document in fine_rank_documents:
      try:
        # 读取文档
        with open(fine_document["path"], "r", encoding="utf-8") as f:
          content = f.read().strip()
          if len(content)<3000:
            base_title_candidates.append(Document(page_content=content, metadata={
              "title": fine_document["title"],
              "path": fine_document["path"],
            }))
          else: # 切分文档
            long_documents_candidtates = self._deal_long_content_document(content, fine_document, user_question)
            base_title_candidates.extend(long_documents_candidtates)

      except Exception as e:
        logger.error(f"当前文件{fine_document['title']}读取失败,原因:{str(e)}")
        continue

    return base_title_candidates

  def _deduplicate(self, documents: List[Document]) -> List[Document]:
    """
    对两路召回的文档进行去重,去重逻辑是标题和文档的前100个字符
    Args:
      documents: 两路召回后的文档

    Returns: 去重后的文档列表

    """
    if not documents:
      return []
    seen = set()
    unique_documents = []
    for document in documents:
      key = (document.metadata["title"], document.page_content[:100])
      if key not in seen: # 当前文档不存在
        seen.add(key)
        unique_documents.append(document)
    return unique_documents
  def _reranking(self, documents: List[Document], user_question: str) -> List[Document]:
    """
    对去重后的文档对象进行相似度得分，并且进行重排序，选取前topk的文档对象返回
    Args:
      documents: 去重后的文档对象
      user_question: 用户提出的问题

    Returns: 相似度得分的topk的文档对象列表

    """
    if not documents:
      return []
    #
    need_computer_documents = []
    need_computer_documents_indices = []
    # 1. 遍历所有的文档对象，对第一路和第二路的短文档进行相似度得分计算
    for index,document in enumerate(documents):
      # 判断是否为第二路的长文档类型
      if "similarity_score" in document.metadata and "chunk_index" in document.metadata: # 第二路不许计算
        continue
      # 第一路和第二路的短文本类型计算相似度分数
      else:
        need_computer_documents.append(document)
        need_computer_documents_indices.append(index)
    # 2. 对于需要计算的文档进行注意力分数计算
    # 2.1 计算用户问题的向量
    user_question_embedding = self.chrome_vector_store.embed_document(user_question)
    # 2.2 计算文档内容的相似度向量
    need_computer_documents_with_title = [f"文档来源：{document.metadata['title']}" + document.page_content for document in need_computer_documents]
    # 2.3 计算文档内容向量
    documents_embedding = self.chrome_vector_store.embed_documents(need_computer_documents_with_title)
    # 2.5 计算相似度分数
    similarities_scores = cosine_similarity([user_question_embedding], documents_embedding).flatten()
    # 3. 将相似度得分注入到文档对象中
    for score, index in zip(similarities_scores, need_computer_documents_indices):
      documents[index].metadata["similarity_score"] = float(score)
    # 4. 对相似度得分进行排序，并返回前两个文档
    return sorted(documents, key=lambda x: x.metadata["similarity_score"], reverse=True)[:2]



  def _deal_long_content_document(self, content:str, fine_document:Dict[str, Any], user_question:str) -> List[Document]:
    """
    切分我们标题对应的长文本，并且计算相似度得分 对每一个chunks
    Args:
      content: 待切分的长文本
      fine_document: 经过精排后的文档元数据
      user_question: 用户提出的问题

    Returns:
      切分后的文档列表
    """
    # 1. 对长文本进行切分
    chunks_list = self.ingestion_processor.document_spliter.split_text(content)
    # 2. 将文档的标题注入到切分后的文档中，已组于后续的语义匹配中
    chunks_list_with_title = [f"文档来源：{fine_document['title']}" + chunk for chunk in chunks_list]
    # 3. 对user_question向量化
    user_question_embedding = self.chrome_vector_store.embed_document(user_question)
    # 4. 对切分后的文档进行向量化
    chunks_embedding = self.chrome_vector_store.embed_documents(chunks_list_with_title)
    # 5. 计算相似度得分
    chunks_similarity_scores = cosine_similarity([user_question_embedding], chunks_embedding).flatten()
    # 6. 选取得分最高的前三个索引
    chunks_similarity_indexs =chunks_similarity_scores.argsort()[-3:][::-1]
    # 7. 将选取到的文档封装成document对象返回
    docs = []
    for index in chunks_similarity_indexs:
       docs.append(Document(page_content=chunks_list[index], metadata={
        "title": fine_document["title"],
        "path": fine_document["path"],
         "similarity_score": chunks_similarity_scores[index],
         "chunk_index": index
      }))
    return docs


if __name__ == '__main__':
  # 测试
  # 计算时间开销
  start_time = time.time()
  ret = RetrievalService()
  ret_document = ret.retrieval("联想手机K900常见问题汇总？")
  for document in ret_document:
    print(document)


