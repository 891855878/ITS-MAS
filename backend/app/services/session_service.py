
from typing import List, Dict, Any
from json import JSONDecodeError


from backend.app.infrastructure.logging.logger import logger
from backend.app.repositories.session_repository import session_repository
class SessionService:
  DEFAULT_SESSION_ID = "default_session"
  def __init__(self):
    self._repo = session_repository

  def prepare_history(self, user_id: str, session_id: str,user_input:str, max_turn: int = 3 ) -> List[Dict[str, Any]]:
    """
    用于加载并且和裁剪用户历史的会话
    Args:
      user_id: 用户id
      session_id: 会话id
      max_turn: 最大会话轮次

    Returns: 用户对话列表
    """
    # 1. 加载用户会话记录
    load_history = self.load_history(user_id, session_id)
    # 2. 拼接用户角色的消息(当前)
    load_history.append({"role": "user", "content":user_input})
    # 2. 裁剪会话记录
    truncate_history = self._truncate_history(load_history, max_turn)

    # 3. 返回历史会话
    return truncate_history

  def load_history(self, user_id: str, session_id: str) -> List[Dict[str, Any]]:
    """
    主要负责：加载历史会话（从文件中读取）
    Args:
        user_id: 用户id
        session_id: 会话id

    Returns:
        List[Dict[str, Any]]

    """
    # 1. 判读session_id是否为空
    target_session_id = session_id if session_id else self.DEFAULT_SESSION_ID

    # 2. 加载
    try:
      session_history = self._repo.load_session(user_id, target_session_id)

      if session_history is None:
        # 构建一个新的结构（系统指令）
        return self._init_system_msg_instruct(target_session_id)
      return session_history
    except  JSONDecodeError as e:
      logger.error(f"用户 {user_id}  会话 {session_id} 文件读取失败 原因 {e}")
      return [{"role": "system", "content": "用户话的文件读取失败"}]

  def save_history(self, user_id: str, session_id: str, history: List[Dict[str, Any]]) -> None:
    """
    保存用户历史会话
    Args:
        user_id: 用户id
        session_id: 会话id
        history: 历史会话

    Returns:
        None
    """
    if not history:
      return
    target_session_id = session_id if session_id else self.DEFAULT_SESSION_ID
    try:
      self._repo.save_session(user_id, target_session_id, history)
    except Exception as e:
      logger.error(f"用户 {user_id}  会话 {session_id} 文件保存失败 错误 {e}")

  def get_all_sessions_memory(self, user_id: str) -> List[Dict[str, Any]]:
    """获取并格式化用户的所有会话列表（用于前端侧边栏展示）。

    Args:
        user_id: 用户唯一标识。

    Returns:
        List[Dict]: 按创建时间倒序排列的会话列表。
        格式示例:
        [
            {
                "session_id": "...",
                "create_time": "...",
                "memory": [...],
                "total_messages": 5
            }, ...
        ]
    """
    # 1. 从 Repo 获取原始元数据
    # 类型提示: List[Tuple[session_id, create_time, data_or_error]]
    raw_sessions = self._repo.get_all_sessions_metadata(user_id)

    formatted_sessions = []

    for session_id, create_time, data_or_error in raw_sessions:
      session_item = {
        "session_id": session_id,
        "create_time": create_time,
      }

      # 2. 处理可能的读取错误 (隔离异常，防止一个文件损坏导致整个列表挂掉)
      if isinstance(data_or_error, Exception):
        logger.error(
          "读取会话 %s 失败: %s", session_id, str(data_or_error)
        )
        session_item.update({
          "memory": [],
          "total_messages": 0,
          "error": "无法读取会话数据",
        })
      else:
        # 3. 正常数据处理：过滤 System 消息，只展示用户可见内容
        memory = data_or_error
        user_visible_memory = [
          msg for msg in memory if msg.get("role") != "system"
        ]
        session_item.update({
          "memory": user_visible_memory,
          "total_messages": len(user_visible_memory),
        })

      formatted_sessions.append(session_item)

    # 4. 排序：按时间倒序（最新的在最前）
    formatted_sessions.sort(
      key=lambda x: x.get("create_time") or "",
      reverse=True
    )

    return formatted_sessions
  def _init_system_msg_instruct(self, session_id) -> List[Dict[str, Any]]:
    """
     初始化一个带系统角色的消息结构
    Args:
        session_id: 会话id

    Returns:
        List[Dict[str, Any]]
    """
    return [{
      "role": "system",
      "content": f"你是一个有记忆的智能体助手，请基于上下文历史会话用户问题 (会话ID {session_id})"
    }]
  def _truncate_history(self, history: List[Dict[str, Any]], max_turn: int) -> List[Dict[str, Any]]:
    """
    裁减历史会话
    Args:
        history: 历史会话
        max_turn: 最大轮次

    Returns:
        List[Dict[str, Any]]
    """
    # 裁剪对话记录，但是对于系统提示的记录一定要保存
    system_msg = [msg for msg in history if msg['role'] == 'system']
    no_system_msgs = [msg for msg in history if msg['role'] != 'system']

    limit_turn = max_turn * 2
    truncate_msgs = no_system_msgs[-limit_turn:]
    return system_msg + truncate_msgs


session_service = SessionService()
if __name__ == "__main__":
  result = session_service.prepare_history("1", "1")
  session_service.save_history("1", "1", result)