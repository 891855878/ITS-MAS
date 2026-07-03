<template>
  <div class="app-container">
    <div v-if="!isLoggedIn" class="login-container">
      <div class="login-form">
        <div class="its-logo-flat login-logo">
          <img src="/its-logo.svg" alt="ITS Logo" width="64" height="64"/>
        </div>
        <h1 class="login-title">ITS 智能交通系统</h1>
        <div class="login-input-group">
          <label for="username">用户名</label>
          <input id="username" v-model="username" type="text" placeholder="请输入用户名" @keyup.enter="handleLogin"/>
        </div>
        <div class="login-input-group">
          <label for="password">密码</label>
          <input id="password" v-model="password" type="password" placeholder="请输入密码" @keyup.enter="handleLogin"/>
        </div>
        <div v-if="loginError" class="login-error">{{ loginError }}</div>
        <button class="login-button" @click="handleLogin">登录</button>
        <div class="login-hint">
          <p>测试用户：root1, root2, root3</p>
          <p>密码：123456</p>
        </div>
      </div>
    </div>

    <template v-else>
      <div class="app-header-bar">
        <div class="header-left">
          <div class="header-logo"><img src="/its-logo.svg" alt="ITS Logo"/></div>
          <span class="header-title">ITS</span>
          <span class="header-subtitle">智能交通系统 · 多智能体协作平台</span>
        </div>
        <div class="header-right">
          <div class="user-avatar-container" ref="avatarContainerRef">
            <div class="user-avatar" @click="toggleUserInfo">{{ currentUser ? currentUser.charAt(0).toUpperCase() : '?' }}</div>
            <div class="user-info-dropdown" v-if="showUserInfo" @click.stop>
              <template v-if="currentUser">
                <span class="user-name">{{ currentUser }}</span>
                <button class="logout-button" @click="handleLogout">退出登录</button>
              </template>
              <template v-else>
                <span class="user-name">当前未登录</span>
                <button class="login-button" @click="goToLogin">请登录</button>
              </template>
            </div>
          </div>
        </div>
      </div>

      <div class="main-content">
        <div class="sidebar-wrapper">
          <div class="sidebar-content" :class="{ expanded: isSidebarExpanded }">
            <div class="sidebar-brand">
              <div class="sidebar-brand-inner">
                <div class="sidebar-logo-wrapper">
                  <div class="logo-glow"></div>
                  <img src="/its-logo.svg" alt="ITS Logo"/>
                </div>
                <div class="sidebar-text-group" v-show="isSidebarExpanded">
                  <span class="sidebar-title">ITS</span>
                  <span class="sidebar-subtitle">智能交通系统</span>
                </div>
              </div>
            </div>

            <div class="session-button-container">
              <a href="/" class="new-chat-btn" @click.prevent="createNewSession">
                <span class="icon"><svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg></span>
                <span class="text">新建会话</span>
                <span class="shortcut"><span class="key">Ctrl</span><span>+</span><span class="key">K</span></span>
              </a>
            </div>

            <div class="navigation-section-label">功能</div>
            <div class="navigation-container">
              <div class="navigation-item" :class="{ selected: selectedNavItem === 'knowledge' }" @click="handleKnowledgeBase">
                <svg class="nav-icon" viewBox="0 0 24 24" fill="none"><path fill="currentColor" fill-rule="evenodd" d="M3.75 7h16.563c0 .48-.007 1.933-.016 3.685.703.172 1.36.458 1.953.837V5.937a2 2 0 0 0-2-2h-6.227a3 3 0 0 1-1.015-.176L9.992 2.677A3 3 0 0 0 8.977 2.5H2.75a2 2 0 0 0-2 2v11.689A3.25 3.25 0 0 0 4 19.439V7zm2.5 12.509a1.75 1.75 0 0 1-.13-.066l-.12-.066v-9.66l10.5-.007v8.099a3.25 3.25 0 0 1-1.274.575l-8.976 1.125zM16 17.308V9.75h4.25v7.614a1.75 1.75 0 0 1-1.607 1.744l-2.26.185A3.25 3.25 0 0 0 16 17.308zM3 5.937v8.942a1.75 1.75 0 0 0 1.5 1.726V5.937c0-.138.112-.25.25-.25h8.034l-.494-.23a3.015 3.015 0 0 1-.44-.207H3.25a.25.25 0 0 0-.25.25z" clip-rule="evenodd"/></svg>
                <span>知识库</span>
              </div>
              <div class="navigation-item" :class="{ selected: selectedNavItem === 'network' }" @click="handleNetworkSearch">
                <svg class="nav-icon" viewBox="0 0 24 24" fill="none"><path fill="currentColor" fill-rule="evenodd" d="M16.5 9a4.5 4.5 0 1 1-9 0 4.5 4.5 0 0 1 9 0zm-1.5 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0z" clip-rule="evenodd"/><path fill="currentColor" fill-rule="evenodd" d="M12 21c-4.97 0-9-4.03-9-9s4.03-9 9-9 9 4.03 9 9-4.03 9-9 9zm0-1.5a7.5 7.5 0 1 0 0-15 7.5 7.5 0 0 0 0 15z" clip-rule="evenodd"/></svg>
                <span>联网搜索</span>
              </div>
              <div class="navigation-item" :class="{ selected: selectedNavItem === 'service' }" @click="handleServiceStation">
                <svg class="nav-icon" viewBox="0 0 24 24" fill="none"><path fill="currentColor" fill-rule="evenodd" d="M12 2a4 4 0 0 0-4 4c0 .424.066.833.188 1.217l-4.3 4.3a3 3 0 0 0 0 4.243l2.586 2.586a1.5 1.5 0 0 0 2.122 0l4.3-4.3A4 4 0 0 0 14 14h3.182A3 3 0 0 0 20 11.182V10.5l2-1.5-1.5-1.5H18l-1.5-1.5-1.5 1.5H14a3 3 0 0 0-2.121.879l-.576.576A4 4 0 0 0 12 2zm-2.5 4a2.5 2.5 0 1 1 5 0 2.5 2.5 0 0 1-5 0zm.62 7.538l-4.3 4.3a.5.5 0 0 0 .708.707l4.3-4.3a4.006 4.006 0 0 1-.707-.707zM14.5 14a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z"/></svg>
                <span>服务站</span>
              </div>
            </div>

            <div class="session-list-label" v-show="isSidebarExpanded">历史会话</div>
            <div class="session-list" v-show="isSidebarExpanded">
              <div v-if="isLoadingSessions" class="session-list-loading">加载中...</div>
              <div v-for="session in sessions" :key="session.session_id" class="session-item" :class="{ active: selectedSessionId === session.session_id }" @click="selectSession(session.session_id)">
                <svg class="session-icon" viewBox="0 0 24 24" fill="none"><path fill="currentColor" fill-rule="evenodd" d="M5.25 3.5a.75.75 0 0 0-.75.75v15.5c0 .414.336.75.75.75h6.25v-1.5H6V4.25h4.75v4.25a.75.75 0 0 0 .75.75h4.75v2.5H17V8.25a.75.75 0 0 0-.22-.53l-4.5-4.5a.75.75 0 0 0-.53-.22H5.25zm9.19 3.5L12 4.56V7h2.44z" clip-rule="evenodd"/><path fill="currentColor" d="M17.5 14.75a.75.75 0 0 0-1.5 0v1.75h-1.75a.75.75 0 0 0 0 1.5H16v1.75a.75.75 0 0 0 1.5 0V18h1.75a.75.75 0 0 0 0-1.5H17.5v-1.75z"/></svg>
                <div class="session-info">
                  <div class="session-title">{{ session.memory && session.memory[0] ? session.memory[0].content.substring(0, 30) + (session.memory[0].content.length > 30 ? '...' : '') : '新会话' }}</div>
                  <div class="session-time">{{ session.create_time ? new Date(session.create_time).toLocaleString('zh-CN') : '' }}</div>
                </div>
              </div>
              <div v-if="!isLoadingSessions && sessions.length === 0" class="session-list-empty">暂无历史会话</div>
            </div>

            <div class="sidebar-footer">
              <button class="toggle-sidebar-btn" @click="toggleSidebar" :title="isSidebarExpanded ? '收起侧边栏' : '展开侧边栏'">{{ isSidebarExpanded ? '‹' : '›' }}</button>
            </div>
          </div>
        </div>

        <div class="display-container">
          <div class="chat-message-container" ref="processContent">
            <div v-if="chatMessages.length === 0" class="chat-empty-state">
              <div class="empty-icon"><svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><line x1="9" y1="10" x2="15" y2="10"/></svg></div>
              <div class="empty-title">开始新的对话</div>
              <div class="empty-desc">在下方输入您的交通相关问题，ITS 多智能体系统将为您提供专业的解答与服务</div>
            </div>
            <div v-for="(msg, index) in chatMessages" :key="index" :class="['message-wrapper', msg.type]">
              <div class="message-role-label" v-if="msg.type === 'THINKING'" @click="toggleThinking(index)">
                <div class="thinking-header">
                  <span class="thinking-text">{{ isProcessing && index === chatMessages.length - 1 ? '思考中...' : '思考过程' }}</span>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="thinking-icon" :class="{ collapsed: msg.collapsed }"><polyline points="6 9 12 15 18 9"></polyline></svg>
                </div>
              </div>
              <div class="message-role-label" v-else-if="msg.type === 'user'"><span class="role-badge"><span class="role-dot"></span>你</span></div>
              <div class="message-role-label" v-else-if="msg.type === 'assistant'"><span class="role-badge"><span class="role-dot"></span>ITS 助手</span></div>
              <div class="message-content" v-show="msg.type !== 'THINKING' || !msg.collapsed">
                <div class="markdown-body" v-html="renderMarkdown(msg.content)"></div>
              </div>
            </div>
          </div>

          <div class="input-area">
            <div class="input-container">
              <div class="textarea-with-button">
                <textarea v-model="userInput" placeholder="请输入您的请求..." @keyup.enter.exact="handleSend()" :disabled="isProcessing" rows="1"></textarea>
                <button class="send-button" :class="{ 'cancel-button': isProcessing }" :disabled="!userInput.trim() && !isProcessing" @click="isProcessing ? handleCancel() : handleSend()">{{ isProcessing ? '■' : '发送' }}</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
<script>
import { ref, computed, onMounted, watch, nextTick, onUnmounted } from 'vue';
import { marked } from 'marked';

// Configure marked options
marked.setOptions({
  breaks: true, // Enable line breaks
  gfm: true,    // Enable GitHub Flavored Markdown
});

// 使用marked库进行markdown渲染
const renderMarkdown = (text) => {
  if (!text) return '';
  try {
    return marked.parse(text);
  } catch (e) {
    console.error('Markdown parsing error:', e);
    return text;
  }
};

export default {
  name: 'App',
  setup() {
    // 登录相关状态
    const isLoggedIn = ref(true);
    // 侧边栏展开/收起状态
    const isSidebarExpanded = ref(true);
    const username = ref('');
    const password = ref('');
    const currentUser = ref('');
    const loginError = ref('');
    // 用户信息显示状态（用于头像点击显示用户信息）
    const showUserInfo = ref(false);
    // 头像和下拉框的引用
    const avatarContainerRef = ref(null);
    
    // 切换用户信息显示/隐藏
    const toggleUserInfo = () => {
      showUserInfo.value = !showUserInfo.value;
    };

    // 点击外部收起下拉菜单
    const handleClickOutside = (event) => {
      // 关闭用户信息下拉框
      if (showUserInfo.value && avatarContainerRef.value && !avatarContainerRef.value.contains(event.target)) {
        showUserInfo.value = false;
      }
      

    };
    
    // 生命周期钩子：组件挂载后添加事件监听器
    onMounted(() => {
      document.addEventListener('click', handleClickOutside);
    });
    
    // 生命周期钩子：组件卸载前移除事件监听器
    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside);
    });
    
    // 初始化时检查localStorage中的用户信息，恢复currentUser
    const savedUserId = localStorage.getItem('currentUserId');
    if (savedUserId) {
      // 定义测试用户列表，与handleLogin中保持一致
      const validUsers = [
        { username: 'root1', password: '123456', userId: 'root1' },
        { username: 'root2', password: '123456', userId: 'root2' },
        { username: 'root3', password: '123456', userId: 'root3' }
      ];
      
      // 查找对应的用户并设置currentUser
      const savedUser = validUsers.find(u => u.userId === savedUserId);
      if (savedUser) {
        currentUser.value = savedUser.username;
      }
    }
    
    // 主界面相关状态
    const userInput = ref('');
    const chatMessages = ref([]); // Unified chat history: { type: 'user'|'assistant'|'THINKING'|'PROCESS', content: string }
    const processMessages = ref([]); // Deprecated, kept for safety
    const answerText = ref(''); // Deprecated, kept for safety
    const processContent = ref(null);
    const isProcessing = ref(false); // 标记是否正在处理请求
    let reader = null; // 保存读取器引用，用于取消请求
    
    // 当前选中的导航项
    const selectedNavItem = ref('');
    


    // 切换思考过程的折叠状态
    const toggleThinking = (index) => {
      const msg = chatMessages.value[index];
      if (msg && msg.type === 'THINKING') {
        msg.collapsed = !msg.collapsed;
      }
    };
    
    // 暴露给模板
    // return {
    //   toggleThinking,
    //   isLoggedIn,
    //   username,
    //   password,
    //   currentUser,
    

    
    // 处理知识库查询
    const handleKnowledgeBase = () => {
      console.log('打开知识库查询');
      // 清空右侧内容但保持页面结构不变
      processMessages.value = [];
      answerText.value = '';
      processContent.value = null;
      selectedNavItem.value = 'knowledge';
      // 清除历史会话选中状态
      selectedSessionId.value = '';
    };
    
    // 处理服务站查询
    const handleNetworkSearch = () => {
  selectedNavItem.value = 'network';
  selectedSessionId.value = '';
  // 联网搜索功能逻辑可以在这里实现
};

const handleServiceStation = () => {
      console.log('打开服务站查询');
      // 清空右侧内容但保持页面结构不变
      processMessages.value = [];
      answerText.value = '';
      processContent.value = null;
      selectedNavItem.value = 'service';
      // 清除历史会话选中状态
      selectedSessionId.value = '';
    };
    
    // 历史会话相关状态
    const sessions = ref([]);
    const selectedSessionId = ref('');
    const isLoadingSessions = ref(false);
    const showSessions = ref(true); // 控制历史会话的显示/隐藏
    
    // 切换历史会话的显示/隐藏
    const toggleSessions = () => {
      showSessions.value = !showSessions.value;
    };

    // 处理登录
    const handleLogin = () => {
      // 清空错误信息
      loginError.value = '';
      
      // 定义测试用户列表
      const validUsers = [
        { username: 'root1', password: '123456', userId: 'root1' },
        { username: 'root2', password: '123456', userId: 'root2' },
        { username: 'root3', password: '123456', userId: 'root3' }
      ];
      
      // 查找用户
      const user = validUsers.find(u => u.username === username.value && u.password === password.value);
      
      if (user) {
        // 登录成功
        isLoggedIn.value = true;
        currentUser.value = user.username;
        // 保存用户ID（在实际应用中可能会保存token）
        localStorage.setItem('currentUserId', user.userId);
        // 登录成功后执行页面滚动到顶部
        window.scrollTo(0, 0);
        // 清空输入
        username.value = '';
        password.value = '';
      } else {
        // 登录失败
        loginError.value = '用户名或密码错误';
      }
    };

    // 获取历史会话数据
    const fetchUserSessions = async () => {
      if (!currentUser.value) return;
      
      isLoadingSessions.value = true;
      try {
        const response = await fetch('http://127.0.0.1:8000/user_sessions', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({"user_id": currentUser.value})
        });
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        if (data.success && data.sessions) {
          sessions.value = data.sessions;
          // 默认选择最新的会话
          if (data.sessions.length > 0 && !selectedSessionId.value) {
            selectSession(data.sessions[0].session_id);
          }
        }
      } catch (error) {
        console.error('Error fetching sessions:', error);
      } finally {
        isLoadingSessions.value = false;
        // 刷新会话列表后：确保最终结果框滚动到底部
        scrollToBottom();
      }
    };


    
    // 新建会话
    const createNewSession = () => {
      // 生成新的会话ID (使用时间戳+随机数确保唯一性)
      const newSessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      
      // 创建新会话对象
      const newSession = {
        session_id: newSessionId,
        create_time: new Date().toISOString(),
        memory: [],
        total_messages: 0
      };
      
      // 将新会话添加到会话列表的最前面
      sessions.value.unshift(newSession);
      
      // 清空当前内容
      processMessages.value = [];
      answerText.value = '';
      userInput.value = '';
      
      // 选中新会话
      selectSession(newSessionId);
    };
    
    // 选择会话
    const selectSession = (sessionId) => {
      selectedSessionId.value = sessionId;
      // 清除导航项选中状态
      selectedNavItem.value = '';
      // 找到选中的会话
      const session = sessions.value.find(s => s.session_id === sessionId);
      
      // 清空当前内容
      chatMessages.value = [];
      processMessages.value = [];
      answerText.value = '';
      
      if (session && session.memory && Array.isArray(session.memory) && session.memory.length > 0) {
        let lastType = null;
        
        session.memory.forEach(msg => {
          if (!msg || !msg.content) return;
          
          // 映射角色类型
          let type = msg.role;
          if (type === 'process') type = 'THINKING';
          
          // 合并连续的思考过程
          if (type === 'THINKING' && lastType === 'THINKING') {
            const lastMsg = chatMessages.value[chatMessages.value.length - 1];
            lastMsg.content += '\n' + msg.content;
          } else {
            chatMessages.value.push({
              type: type, // 'user', 'assistant', 'THINKING'
              content: msg.content
            });
          }
          lastType = type;
        });
        
        // 滚动到底部
        nextTick(() => {
          scrollToBottom();
        });
      }
    };
    
    // 处理登出
    const handleLogout = () => {
      isLoggedIn.value = false;
      currentUser.value = '';
      localStorage.removeItem('currentUserId');
      // 清空聊天内容
      processMessages.value = [];
      answerText.value = '';
      userInput.value = '';
      // 清空会话列表
      sessions.value = [];
      selectedSessionId.value = '';
    };
    
    // 跳转到登录页面
    const goToLogin = () => {
      isLoggedIn.value = false;
      currentUser.value = '';
      localStorage.removeItem('currentUserId');
    };
    
    // 处理发送请求
      const handleSend = async (event) => {
        // 阻止回车键的默认行为（插入换行）
        if (event) {
          event.preventDefault();
        }
        if (!userInput.value.trim()) return;
        
        // 立即强制滚动到页面顶部，防止页面下移
        window.scrollTo(0, 0);
        
        // 检查登录状态，只有点击发送时才检查
        const userId = localStorage.getItem('currentUserId');
        if (!userId) {
          // 如果没有登录凭证，跳转到登录页面
          isLoggedIn.value = false;
          return;
        }
        
        // 设置处理状态
        isProcessing.value = true;
        
        // 自动收起之前的思考过程
        chatMessages.value.forEach(msg => {
          if (msg.type === 'THINKING') {
            msg.collapsed = true;
          }
        });
        
        // 清空中间流程消息，但保留最终结果框中的历史会话内容
        // 注意：请求结束后会保留处理过程中的最后一条消息
        processMessages.value = [];
        
        // 将会话显示逻辑与历史会话保持一致：添加用户消息
        chatMessages.value.push({
          type: 'user',
          content: userInput.value.trim()
        });
        
        // 兼容旧变量（防止其他引用报错）
        const userMessage = `<div class="user-message">${userInput.value.trim()}</div>\n\n`;
        if (selectedSessionId.value && answerText.value) {
          answerText.value += userMessage;
        } else {
          answerText.value = userMessage;
        }
        
        // 确保userId有值，使用currentUser作为备选
        const finalUserId = userId || currentUser.value;
        
        // 请求发起时：添加用户消息后立即滚动到结果框底部
        scrollToBottom();
        
        // 准备请求数据，包含用户ID和选中的会话ID
        const requestData = {
          query: userInput.value.trim(),
          context: { 
            user_id: finalUserId,
            session_id: selectedSessionId.value || ''
          }
        };
        

        
        console.log('发送请求，会话ID:', selectedSessionId.value);
        
        console.log('发送请求，用户ID:', finalUserId);
        
        try {
          // 调用后端API
          const response = await fetch('http://127.0.0.1:8000/query', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
          });
          
          if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
          }
          
          // 处理流式响应
        reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
              // 处理最后一块数据
              if (buffer.trim()) {
                processSSEData(buffer);
                buffer = ''; // 清空缓冲区
              }
              break;
            }
          
          // 解码数据并累积到缓冲区
          const chunk = decoder.decode(value, { stream: true });
          buffer += chunk;
          
          // 按行分割并处理完整的行
          const lines = buffer.split('\n');
          
          // 除了最后一行（可能不完整）外，处理所有行
          for (let i = 0; i < lines.length - 1; i++) {
            const line = lines[i];
            if (line.trim()) {
              processSSEData(line);
            }
          }
          
          // 保留最后一行作为不完整的缓冲区
          buffer = lines[lines.length - 1];
        }
          
        } catch (error) {
          if (!error.name || error.name !== 'AbortError') {
            const errorMsg = `请求失败: ${error.message}`;
            streamTextToProcess(errorMsg + '\n');
            processMessages.value.push({
              type: 'PROCESS',
              text: errorMsg
            });
            console.error('Error:', error);
          }
        } finally {
          isProcessing.value = false;
          reader = null;
          
          // 请求结束时：确保最终结果框滚动到底部
          scrollToBottom();

          // 请求结束后，不自动收起思考过程，保持展开状态以便用户查看
          // const lastMsg = chatMessages.value[chatMessages.value.length - 1];
          // for (let i = chatMessages.value.length - 1; i >= 0; i--) {
          //    if (chatMessages.value[i].type === 'THINKING') {
          //      chatMessages.value[i].collapsed = true;
          //      break; 
          //    }
          // }
          
          // 会话请求结束后刷新历史会话区域
          fetchUserSessions();
        }
        
        // 清空输入框
        userInput.value = '';
      };
      
      // 处理SSE格式的数据
    const processSSEData = (data) => {
      try {
        if (typeof data !== 'string') return;

        if (data.startsWith('data:')) {
          const jsonStr = data.substring(5).trim();

          if (jsonStr) {
            try {
              const parsedData = JSON.parse(jsonStr);

              let kind; // 变量名改为 kind
              let text;

              // -----------------------------------------------------------
              // 适配新的 StreamPacket 结构
              // 结构: { content: { kind: "...", text: "...", ... }, ... }
              // -----------------------------------------------------------
              if (parsedData.content && typeof parsedData.content === 'object') {
                // 1. 获取文本内容
                text = parsedData.content.text;

                // 2. 获取内容分类 (kind)
                if (parsedData.content.kind) {
                  // 新版后端字段名为 kind
                  kind = parsedData.content.kind;
                } else if (parsedData.content.type) {
                  // 兼容旧版字段名 type
                  kind = parsedData.content.type;
                }

                // 3. 处理结束信号 (如果内容是 FinishMessageBody)
                if (parsedData.status === 'FINISHED' || parsedData.content.contentType === 'sagegpt/finish') {
                   // 可以在这里处理结束逻辑，目前前端主要靠流结束自动处理
                   return;
                }
              }

              // -----------------------------------------------------------
              // 降级兼容旧逻辑 (防止后端回滚导致前端挂掉)
              // -----------------------------------------------------------
              else if (parsedData.type && parsedData.content) {
                kind = parsedData.type;
                text = parsedData.content;
              }

              // -----------------------------------------------------------
              // 根据 kind 分发处理逻辑
              // -----------------------------------------------------------
              if (kind && text) {
                // console.log('Processing kind:', kind, 'text:', text); // 调试日志

                switch (kind) {
                  case 'ANSWER':
                    stopThinkingAnimation();
                    streamTextToAnswer(text);
                    break;

                  case 'THINKING':
                    streamTextToProcess(text);
                    break;

                  case 'PROCESS':
                    streamTextToProcess(text + '\n');
                    // 兼容旧的 processMessages 数组
                    processMessages.value = [...processMessages.value, {
                      type: 'PROCESS', // 前端内部状态可以暂时保留叫 type，或者你也想改成 kind？建议暂时不动内部状态
                      text: text
                    }];
                    scrollToBottom();
                    break;

                  default:
                    console.log('Unknown content kind:', kind);
                    // 默认作为 PROCESS 处理
                    streamTextToProcess(text + '\n');
                }
              }
            } catch (jsonError) {
              console.error('JSON parse error:', jsonError);
            }
          }
        }
      } catch (error) {
        console.error('Error processing SSE data:', error);
      }
    };
      
      // 处理取消请求
      const handleCancel = () => {
        if (reader) {
          reader.cancel();
          reader = null;
        }
        isProcessing.value = false;
        // 取消请求时停止思考动画
        stopThinkingAnimation();
        
        streamTextToProcess('请求已取消\n');
        processMessages.value.push({
          type: 'PROCESS',
          text: '请求已取消'
        });
      };

    // 移除未使用的handleStreamingResponse函数

    // 流式更新答案文本（使用Markdown渲染）
    const streamTextToAnswer = (text) => {
      // 忽略打断思考过程的纯空白字符
      const lastMsg = chatMessages.value[chatMessages.value.length - 1];
      if ((!text || !text.trim()) && lastMsg && lastMsg.type !== 'assistant') {
        return;
      }

      // 处理文本：将多个空格替换为单个空格，多个换行替换为单个换行
      text = text
      // .replace(/[ \t]+/g, ' ')  // 将多个连续空白字符（包括空格、制表符等）替换为单个空格
      .replace(/ +/g, ' ')  // 将多个连续空白字符（包括空格、制表符等）替换为单个空格
      .replace(/\n+/g, '\n'); // 将多个连续换行符替换为单个换行符
      
      // 更新统一的聊天记录
      // const lastMsg = chatMessages.value[chatMessages.value.length - 1]; // 已在函数开头声明
      if (lastMsg && lastMsg.type === 'assistant') {
        lastMsg.content += text;
      } else {
        chatMessages.value.push({ type: 'assistant', content: text });
      }
      chatMessages.value = [...chatMessages.value]; // Trigger reactivity
      
      // 兼容旧变量
      answerText.value += text;
      
      // 后端返回数据时：确保最终结果框滚动到底部
      scrollToBottom();
    };
    
    // 流式更新处理消息
    const streamTextToProcess = (text) => {
      // 更新统一的聊天记录
      const lastMsg = chatMessages.value[chatMessages.value.length - 1];
      if (lastMsg && lastMsg.type === 'THINKING') {
        lastMsg.content += text;
        // 如果是新消息且正在处理中，确保展开
        if (isProcessing.value && lastMsg.collapsed === undefined) {
           // 使用 reactive 属性，初始化为 false (展开)
           lastMsg.collapsed = false;
        }
      } else {
        chatMessages.value.push({ 
          type: 'THINKING', 
          content: text,
          collapsed: false // 默认为展开状态
        });
      }
      chatMessages.value = [...chatMessages.value];
      
      // 兼容旧变量
      const lastProcessMsg = processMessages.value[processMessages.value.length - 1];
      if (lastProcessMsg && lastProcessMsg.type === 'THINKING') {
        lastProcessMsg.text += text;
        processMessages.value = [...processMessages.value];
      } else {
        processMessages.value = [...processMessages.value, {
          type: 'THINKING',
          text: text
        }];
      }
      
      scrollToBottom();
    };
    
    // 移除旧的思考动画逻辑，避免覆盖文本内容
    const startThinkingAnimation = () => {
      // 这里的逻辑已移除，由CSS处理动画效果
    };
    
    // 停止思考动画
    const stopThinkingAnimation = () => {
      // 这里的逻辑已移除
    };
    
    // 保留上面的processSSEData函数实现
      
      // 处理响应数据（兼容旧格式）
      const handleResponseData = (data) => {
        if (data.type === 'ANSWER') {
          // 收到答案时停止思考动画
          stopThinkingAnimation();
          streamTextToAnswer(data.content);
        } else if (data.type === 'THINKING') {
          // THINKING内容使用streamTextToProcess函数处理
          streamTextToProcess(data.content);
        } else if (data.type === 'PROCESS') {
          // 收到其他处理消息时停止思考动画
          stopThinkingAnimation();
          processMessages.value.push({ type: 'PROCESS', text: data.content });
          scrollToBottom();
        }
      };

    // 滚动到底部
    const scrollToBottom = () => {
      setTimeout(() => {
        // 滚动新的消息容器
        const chatContainer = document.querySelector('.chat-message-container');
        if (chatContainer) {
          chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
        // 确保页面不整体滚动，无条件强制滚动到顶部
        window.scrollTo(0, 0);
      }, 0);
    };

    // 监听登录状态变化，登录成功后获取会话列表
    watch(isLoggedIn, (newVal) => {
      if (newVal && currentUser.value) {
        fetchUserSessions();
      }
    });
    
    // 组件挂载时检查登录状态并获取会话列表
    onMounted(() => {
      if (isLoggedIn.value && currentUser.value) {
        fetchUserSessions();

        // 组件挂载默认加载时：确保最终结果框滚动到底部
        nextTick(() => {
          scrollToBottom();
        });
      }
      
      // 添加键盘快捷键监听器
      document.addEventListener('keydown', handleKeyDown);
    });
    
    onUnmounted(() => {
      // 移除键盘快捷键监听器
      document.removeEventListener('keydown', handleKeyDown);
    });
    
    // 处理键盘快捷键
    const handleKeyDown = (event) => {
      // Ctrl+K 快捷键新建会话
      if ((event.ctrlKey || event.metaKey) && event.key === 'k') {
        event.preventDefault();
        createNewSession();
      }
    };
    
    // 切换侧边栏展开/收起状态
    const toggleSidebar = () => {
      isSidebarExpanded.value = !isSidebarExpanded.value;
      console.log('侧边栏状态:', isSidebarExpanded.value ? '展开' : '收起');
    };
    
    return {
      // 登录相关状态
      isLoggedIn,
      username,
      password,
      currentUser,
      loginError,
      showUserInfo,
      toggleUserInfo,
      avatarContainerRef,
      handleLogin,
      handleLogout,
      goToLogin,
      // 主界面相关
      userInput,
      chatMessages,
      processMessages,
      answerText,
      processContent,
      isProcessing,
      handleSend,
      handleCancel,
      renderMarkdown,
      // 历史会话相关
      sessions,
      selectedSessionId,
      isLoadingSessions,
      showSessions,
      toggleSessions,
      // 导航栏相关
      selectedNavItem,
      handleKnowledgeBase,
  handleNetworkSearch,
  handleServiceStation,
      selectSession,
      fetchUserSessions,
      createNewSession,

      // 侧边栏相关
      isSidebarExpanded,
      toggleSidebar,
      // 思考过程相关
      toggleThinking
    };
  }
};
</script>






<style>
/* ============================================================
   App.vue Component Styles — Light Theme v2
   ============================================================ */

/* Thinking process header */
.thinking-header {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  user-select: none;
  padding: 2px 0;
  color: var(--text-muted);
  transition: color 0.2s ease;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.3px;
  text-transform: uppercase;
}

.thinking-header:hover {
  color: var(--text-secondary);
}

.thinking-text {
  font-weight: 500;
}

.thinking-icon {
  transition: transform 0.3s ease;
  width: 13px;
  height: 13px;
}

.thinking-icon.collapsed {
  transform: rotate(-90deg);
}

/* Session list extras */
.session-list-loading,
.session-list-empty {
  padding: 20px 12px;
  text-align: center;
  font-size: 12px;
  color: var(--text-muted);
}

/* Model selector */
.model-down {
  padding-left: 50px;
  margin-top: 10px;
}

/* ============================================================
   Markdown deep styles
   ============================================================ */
:deep(h1) {
  font-size: 22px;
  margin: 14px 0 8px;
  color: var(--text-primary);
}

:deep(h2) {
  font-size: 19px;
  margin: 12px 0 6px;
  color: var(--text-primary);
}

:deep(h3) {
  font-size: 17px;
  margin: 10px 0 5px;
  color: var(--text-primary);
}

:deep(p) {
  margin: 6px 0;
  line-height: 1.7;
}

:deep(ul), :deep(ol) {
  margin: 6px 0;
  padding-left: 22px;
}

:deep(li) {
  margin: 3px 0;
}

:deep(pre) {
  background-color: #f4f5f8;
  padding: 14px 16px;
  border-radius: 8px;
  overflow-x: auto;
  border: 1px solid var(--border-light);
  font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 13px;
  line-height: 1.5;
}

:deep(code) {
  background-color: var(--bg-hover);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 0.9em;
  color: #e74c5e;
}

:deep(pre code) {
  background: transparent;
  padding: 0;
  color: var(--text-primary);
  font-size: 13px;
}

:deep(strong) {
  font-weight: 600;
}

:deep(em) {
  font-style: italic;
}

:deep(a) {
  color: var(--primary);
  text-decoration: none;
}

:deep(a:hover) {
  text-decoration: underline;
}

:deep(blockquote) {
  margin: 8px 0;
  padding: 6px 16px;
  border-left: 3px solid var(--primary-light);
  color: var(--text-secondary);
  background: var(--bg-hover);
  border-radius: 0 8px 8px 0;
}

:deep(table) {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0;
  font-size: 14px;
}

:deep(table th) {
  background-color: var(--bg-hover);
  font-weight: 600;
  padding: 8px 12px;
  border: 1px solid var(--border-light);
  text-align: left;
}

:deep(table td) {
  padding: 6px 12px;
  border: 1px solid var(--border-light);
}

:deep(img) {
  max-width: 100%;
  border-radius: 8px;
  margin: 8px 0;
  box-shadow: var(--shadow-sm);
}

:deep(hr) {
  border: none;
  border-top: 1px solid var(--border-light);
  margin: 16px 0;
}

/* ============================================================
   Responsive
   ============================================================ */
@media (max-width: 768px) {
  .app-container {
    gap: 0;
  }
}

@media (max-width: 480px) {
  .app-container {
    padding: 0;
  }
}
</style>


