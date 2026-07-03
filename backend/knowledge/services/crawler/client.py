
import requests
import os
from backend.knowledge.services.crawler.parser import HtmlParser
from http.client import HTTPException
from backend.knowledge.config.settings import settings

class KnowledgeApiClient:

  def fetch_knowledge_content(knowledgeNo:int):
    try:
      # https://iknow.lenovo.com.cn/knowledgeapi/api/knowledge/knowledgeDetails?knowledgeNo=9999
      knowledge_base_url=f"{settings.KNOWLEDGE_BASE_URL}/knowledgeapi/api/knowledge/knowledgeDetails"
      params = {
        "knowledgeNo": knowledgeNo
      }
      response = requests.get(knowledge_base_url, params=params)
      response.raise_for_status()
      response_json = response.json()
      return response_json['data']
    except HTTPException as e:
      raise HTTPException(f"发送知识库请求失败:{e}")


if __name__ == "__main__":
  knowledge_content = KnowledgeApiClient.fetch_knowledge_content(knowledgeNo=1)

  print(f"知识库1数据内容:\n{knowledge_content}")
  http_parse = HtmlParser()
  md_content = http_parse.parse_html_to_markdown(1, knowledge_content)

  file_name_path = os.path.dirname(__file__)

  file_name = os.path.join(file_name_path, "test_01.md")

  with open(file_name, 'w', encoding='utf-8') as f:
    f.write(md_content)
