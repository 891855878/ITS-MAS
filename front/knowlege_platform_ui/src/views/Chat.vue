<template>
  <div class="chat-container">
    <div class="chat-box">
      <div class="chat-header">
        <div class="chat-header-left">
          <div class="chat-header-icon">
            <el-icon><ChatDotRound /></el-icon>
          </div>
          <div class="chat-header-text">
            <span class="chat-header-title">ITS 智能助手</span>
            <span class="chat-header-status">
              <span class="status-dot"></span>
              在线 · 基于知识库回答
            </span>
          </div>
        </div>
      </div>

      <div class="messages" ref="messagesRef">
        <div v-if="messages.length === 0" class="empty-state">
          <div class="empty-icon-wrapper">
            <el-icon :size="44"><ChatDotRound /></el-icon>
          </div>
          <p class="empty-title">开始提问</p>
          <p class="empty-desc">我将基于知识库为您智能解答，请输入您的问题</p>
          <div class="empty-suggestions">
            <div class="suggestion-chip" @click="quickAsk('知识库中都有哪些文档？')">
              <el-icon><Search /></el-icon> 知识库有哪些文档？
            </div>
            <div class="suggestion-chip" @click="quickAsk('帮我总结一下知识库的内容')">
              <el-icon><Notebook /></el-icon> 总结知识库内容
            </div>
          </div>
        </div>

        <div
          v-for="(msg, index) in messages"
          :key="index"
          class="message-item"
          :class="msg.role"
        >
          <div class="avatar">
            <div class="avatar-inner" :class="msg.role">
              <el-icon v-if="msg.role === 'assistant'"><Service /></el-icon>
              <el-icon v-else><User /></el-icon>
            </div>
          </div>
          <div class="message-content">
            <div class="message-meta">
              <span class="message-sender">{{ msg.role === 'user' ? '你' : 'ITS 助手' }}</span>
              <span v-if="msg.time" class="message-time">{{ msg.time }}</span>
            </div>
            <div class="bubble" :class="msg.role">
              <div v-if="msg.loading" class="typing-indicator">
                <span></span><span></span><span></span>
              </div>
              <div v-else class="markdown-body" v-html="formatContent(msg.content)"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="input-area">
        <div class="input-wrapper">
          <el-input
            v-model="input"
            placeholder="请输入您的问题..."
            :rows="2"
            type="textarea"
            resize="none"
            @keydown.enter.prevent="handleSend"
            class="chat-input"
          />
          <el-button
            type="primary"
            class="send-btn"
            @click="handleSend"
            :loading="loading"
            :disabled="!input.trim()"
            round
          >
            <el-icon v-if="!loading"><Promotion /></el-icon>
            <span v-if="!loading">发送</span>
          </el-button>
        </div>
        <div class="input-footer">
          <span class="hint">按 Enter 发送 · Shift + Enter 换行</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { queryKnowledge } from '@/api/knowledge'
import { User, Service, Promotion, ChatDotRound, Search, Notebook } from '@element-plus/icons-vue'
import { marked } from 'marked'

const input = ref('')
const loading = ref(false)
const messages = ref([])
const messagesRef = ref(null)

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTo({
        top: messagesRef.value.scrollHeight,
        behavior: 'smooth'
      })
    }
  })
}

const formatContent = (text) => {
  if (!text) return ''
  return marked(text)
}

const quickAsk = (question) => {
  input.value = question
  handleSend()
}

const handleSend = async () => {
  if (!input.value.trim() || loading.value) return

  const question = input.value.trim()
  input.value = ''

  const now = new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })

  messages.value.push({
    role: 'user',
    content: question,
    time: now
  })
  scrollToBottom()

  loading.value = true
  messages.value.push({
    role: 'assistant',
    content: '',
    loading: true,
    time: now
  })
  scrollToBottom()

  try {
    const res = await queryKnowledge({ question })
    const botMsg = messages.value[messages.value.length - 1]
    botMsg.loading = false
    botMsg.content = res.answer
  } catch (error) {
    const botMsg = messages.value[messages.value.length - 1]
    botMsg.loading = false
    botMsg.content = '抱歉，查询出错，请稍后重试。'
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<style lang="scss" scoped>
.chat-container {
  height: calc(100vh - 52px - 56px);
  display: flex;
  flex-direction: column;
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
}

.chat-box {
  flex: 1;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.chat-header {
  padding: 16px 24px;
  border-bottom: 1px solid #f1f5f9;
  display: flex;
  align-items: center;
  justify-content: space-between;

  .chat-header-left {
    display: flex;
    align-items: center;
    gap: 12px;

    .chat-header-icon {
      width: 38px;
      height: 38px;
      background: linear-gradient(135deg, #2563eb, #3b82f6);
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      font-size: 20px;
      box-shadow: 0 2px 8px rgba(37, 99, 235, 0.2);
    }

    .chat-header-text {
      display: flex;
      flex-direction: column;

      .chat-header-title {
        font-size: 15px;
        font-weight: 600;
        color: #0f172a;
      }

      .chat-header-status {
        font-size: 12px;
        color: #64748b;
        display: flex;
        align-items: center;
        gap: 6px;
        margin-top: 2px;

        .status-dot {
          width: 6px;
          height: 6px;
          background: #22c55e;
          border-radius: 50%;
          display: inline-block;
        }
      }
    }
  }
}

.messages {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 4px;

  .empty-state {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 12px;

    .empty-icon-wrapper {
      width: 80px;
      height: 80px;
      background: linear-gradient(135deg, #eef2ff, #f0f4ff);
      border-radius: 24px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #2563eb;
      margin-bottom: 4px;
    }

    .empty-title {
      color: #0f172a;
      font-size: 18px;
      font-weight: 600;
      margin: 0;
    }

    .empty-desc {
      color: #64748b;
      font-size: 14px;
      margin: 0;
    }

    .empty-suggestions {
      display: flex;
      gap: 10px;
      margin-top: 12px;

      .suggestion-chip {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 16px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        font-size: 13px;
        color: #475569;
        cursor: pointer;
        transition: all 0.2s ease;

        .el-icon {
          font-size: 14px;
          color: #2563eb;
        }

        &:hover {
          border-color: #2563eb;
          background: #eef2ff;
          color: #2563eb;
          transform: translateY(-1px);
          box-shadow: 0 2px 8px rgba(37, 99, 235, 0.1);
        }
      }
    }
  }
}

.message-item {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  animation: messageSlideIn 0.3s ease;

  &.user {
    flex-direction: row-reverse;

    .message-content {
      align-items: flex-end;

      .message-meta {
        flex-direction: row-reverse;
      }

      .bubble {
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        color: #fff;
        border-top-right-radius: 4px;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.15);
      }
    }

    .avatar {
      .avatar-inner.user {
        background: linear-gradient(135deg, #3b82f6, #1d4ed8);
      }
    }
  }

  &.assistant {
    .message-content {
      align-items: flex-start;

      .bubble {
        background: #f8fafc;
        color: #1e293b;
        border: 1px solid #e2e8f0;
        border-top-left-radius: 4px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
      }
    }

    .avatar {
      .avatar-inner.assistant {
        background: linear-gradient(135deg, #64748b, #475569);
      }
    }
  }
}

.avatar {
  flex-shrink: 0;

  .avatar-inner {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-size: 18px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
  }
}

.message-content {
  display: flex;
  flex-direction: column;
  max-width: 72%;
  gap: 4px;

  .message-meta {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0 4px;

    .message-sender {
      font-size: 12px;
      font-weight: 600;
      color: #64748b;
    }

    .message-time {
      font-size: 11px;
      color: #94a3b8;
    }
  }

  .bubble {
    padding: 12px 16px;
    border-radius: 12px;
    line-height: 1.6;
    font-size: 14px;
    word-break: break-word;

    :deep(.markdown-body) {
      p {
        margin: 0 0 8px 0;
        &:last-child { margin-bottom: 0; }
      }

      a {
        color: #2563eb;
        text-decoration: none;
        &:hover { text-decoration: underline; color: #1d4ed8; }
      }

      ul, ol {
        padding-left: 20px;
        margin: 6px 0;
      }

      li {
        margin: 2px 0;
      }

      strong {
        color: #0f172a;
      }

      code {
        background-color: #e2e8f0;
        padding: 0.2em 0.4em;
        border-radius: 6px;
        font-family: 'SF Mono', 'Fira Code', 'Cascadia Code', monospace;
        font-size: 0.9em;
        color: #d63384;
      }

      pre {
        background: #f1f5f9;
        padding: 14px 16px;
        border-radius: 10px;
        overflow-x: auto;
        margin: 10px 0;
        border: 1px solid #e2e8f0;

        code {
          background-color: transparent;
          padding: 0;
          color: #1e293b;
          font-size: 13px;
          line-height: 1.5;
        }
      }

      blockquote {
        border-left: 3px solid #2563eb;
        margin: 8px 0;
        padding: 4px 12px;
        color: #64748b;
        background: #f8fafc;
        border-radius: 0 6px 6px 0;
      }

      table {
        border-collapse: collapse;
        margin: 10px 0;
        width: 100%;
        font-size: 13px;

        th, td {
          border: 1px solid #e2e8f0;
          padding: 8px 12px;
          text-align: left;
        }

        th {
          background: #f1f5f9;
          color: #1e293b;
          font-weight: 600;
        }

        tr:nth-child(even) {
          background: #f8fafc;
        }
      }

      img {
        max-width: 100%;
        border-radius: 8px;
        margin: 10px 0;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
      }

      hr {
        border: none;
        border-top: 1px solid #e2e8f0;
        margin: 16px 0;
      }

      h1, h2, h3, h4, h5, h6 {
        color: #0f172a;
        margin: 12px 0 8px;
        &:first-child { margin-top: 0; }
      }
    }
  }
}

.input-area {
  padding: 16px 20px 12px;
  background: #ffffff;
  border-top: 1px solid #e2e8f0;

  .input-wrapper {
    display: flex;
    gap: 10px;
    align-items: flex-end;

    :deep(.chat-input) {
      .el-textarea__inner {
        background-color: #f8fafc;
        border: 1px solid #d0d5dd;
        border-radius: 12px;
        color: #1e293b;
        padding: 10px 14px;
        font-size: 14px;
        line-height: 1.5;
        transition: all 0.2s ease;

        &:focus {
          border-color: #2563eb;
          box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.08);
        }

        &::placeholder {
          color: #94a3b8;
        }
      }
    }

    .send-btn {
      height: 42px;
      padding: 0 22px;
      background: linear-gradient(135deg, #2563eb, #3b82f6);
      border: none;
      font-size: 14px;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s ease;
      flex-shrink: 0;
      box-shadow: 0 2px 6px rgba(37, 99, 235, 0.2);

      &:hover:not(:disabled) {
        background: linear-gradient(135deg, #3b82f6, #60a5fa);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
      }

      &:active:not(:disabled) {
        transform: translateY(0);
      }

      &:disabled {
        background: #e2e8f0;
        color: #94a3b8;
        box-shadow: none;
      }
    }
  }

  .input-footer {
    display: flex;
    justify-content: flex-end;
    margin-top: 6px;

    .hint {
      color: #cbd5e1;
      font-size: 11px;
    }
  }
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 0;

  span {
    display: inline-block;
    width: 7px;
    height: 7px;
    background-color: #94a3b8;
    border-radius: 50%;
    animation: typingBounce 1.4s infinite ease-in-out both;

    &:nth-child(1) { animation-delay: -0.32s; }
    &:nth-child(2) { animation-delay: -0.16s; }
    &:nth-child(3) { animation-delay: 0s; }
  }
}

@keyframes typingBounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}

@keyframes messageSlideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
