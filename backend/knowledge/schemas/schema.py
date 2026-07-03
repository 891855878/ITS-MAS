from pydantic import BaseModel


class UpdataResponse(BaseModel):
    """
    上传文件响应模型
    """
    status:str
    message: str
    file_name: str
    chunks_added:int


class QueryResponse(BaseModel):
    """
    查询结果模型
    """
    question: str
    answer: str

class QUeryRequest(BaseModel):
    """
    查询请求模型
    """
    question: str