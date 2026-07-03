<template>
  <div class="app-wrapper">
    <div class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              <path d="M2 17l10 5 10-5"/>
              <path d="M2 12l10 5 10-5"/>
            </svg>
          </div>
          <div class="logo-text">
            <span class="logo-title">ITS Knowledge</span>
            <span class="logo-badge">v1.0</span>
          </div>
        </div>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        class="sidebar-menu"
      >
        <div class="menu-section-label">导航菜单</div>
        <el-menu-item index="/knowledge">
          <el-icon class="menu-icon"><Files /></el-icon>
          <span>知识库管理</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon class="menu-icon"><ChatDotRound /></el-icon>
          <span>智能问答</span>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <div class="user-info">
          <div class="user-avatar">A</div>
          <div class="user-detail">
            <span class="user-name">管理员</span>
            <span class="user-role">知识库运维</span>
          </div>
        </div>
      </div>
    </div>
    <div class="main-container">
      <div class="main-header">
        <div class="header-left">
          <div class="header-breadcrumb">
            <el-icon><HomeFilled /></el-icon>
            <span class="separator">/</span>
            <span class="current">{{ route.meta?.title }}</span>
          </div>
        </div>
        <div class="header-right">
          <span class="header-time">{{ currentTime }}</span>
        </div>
      </div>
      <div class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade-transform" mode="out-in">
            <keep-alive>
              <component :is="Component" />
            </keep-alive>
          </transition>
        </router-view>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { HomeFilled } from '@element-plus/icons-vue'

const route = useRoute()
const activeMenu = computed(() => route.path)

const currentTime = ref('')
let timer = null

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
  clearInterval(timer)
})
</script>

<style lang="scss" scoped>
.app-wrapper {
  display: flex;
  height: 100vh;
  background-color: #f0f2f5;
  overflow: hidden;
}

.sidebar {
  width: 240px;
  min-width: 240px;
  background: #ffffff;
  border-right: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
  box-shadow: 1px 0 12px rgba(0, 0, 0, 0.04);
  z-index: 100;
  position: relative;

  .sidebar-header {
    padding: 20px 20px 16px;
    border-bottom: 1px solid #f1f5f9;

    .logo {
      display: flex;
      align-items: center;
      gap: 12px;

      .logo-icon {
        width: 38px;
        height: 38px;
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25);
      }

      .logo-text {
        display: flex;
        flex-direction: column;

        .logo-title {
          font-size: 16px;
          font-weight: 700;
          color: #0f172a;
          letter-spacing: 0.3px;
        }

        .logo-badge {
          font-size: 10px;
          color: #94a3b8;
          font-weight: 500;
          letter-spacing: 0.5px;
          margin-top: 1px;
        }
      }
    }
  }

  .sidebar-menu {
    border-right: none;
    background-color: transparent;
    padding: 12px 12px;

    .menu-section-label {
      font-size: 10px;
      font-weight: 600;
      color: #94a3b8;
      text-transform: uppercase;
      letter-spacing: 1px;
      padding: 8px 12px 6px;
    }

    .el-menu-item {
      margin: 2px 0;
      padding: 0 12px;
      height: 42px;
      line-height: 42px;
      border-radius: 8px;
      transition: all 0.2s ease;
      color: #475569;
      font-size: 13.5px;

      &:hover {
        background-color: #f1f5f9;
        color: #1e293b;
      }

      &.is-active {
        background: linear-gradient(135deg, #eef2ff, #f0f4ff);
        color: #2563eb;
        font-weight: 500;

        .menu-icon {
          color: #2563eb;
        }

        &::before {
          content: '';
          position: absolute;
          left: -12px;
          top: 50%;
          transform: translateY(-50%);
          width: 3px;
          height: 18px;
          background: #2563eb;
          border-radius: 0 3px 3px 0;
          box-shadow: 0 0 6px rgba(37, 99, 235, 0.3);
        }
      }
    }

    .menu-icon {
      margin-right: 10px;
      font-size: 17px;
      color: #94a3b8;
      transition: color 0.2s;
    }
  }

  .sidebar-footer {
    margin-top: auto;
    padding: 16px;
    border-top: 1px solid #f1f5f9;

    .user-info {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px;

      .user-avatar {
        width: 34px;
        height: 34px;
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 14px;
        font-weight: 600;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.2);
      }

      .user-detail {
        display: flex;
        flex-direction: column;

        .user-name {
          font-size: 13px;
          font-weight: 600;
          color: #1e293b;
        }

        .user-role {
          font-size: 11px;
          color: #94a3b8;
          margin-top: 1px;
        }
      }
    }
  }
}

.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;

  .main-header {
    height: 52px;
    min-height: 52px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 28px;
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid #e2e8f0;
    z-index: 10;

    .header-left {
      .header-breadcrumb {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 13px;
        color: #94a3b8;

        .el-icon {
          font-size: 14px;
          color: #64748b;
        }

        .separator {
          color: #cbd5e1;
        }

        .current {
          color: #1e293b;
          font-weight: 500;
        }
      }
    }

    .header-right {
      .header-time {
        font-size: 13px;
        color: #64748b;
        font-variant-numeric: tabular-nums;
        letter-spacing: 0.5px;
      }
    }
  }

  .main-content {
    flex: 1;
    padding: 28px;
    overflow-y: auto;
    background:
      radial-gradient(ellipse at 20% 0%, rgba(37, 99, 235, 0.03) 0%, transparent 50%),
      radial-gradient(ellipse at 80% 100%, rgba(37, 99, 235, 0.02) 0%, transparent 50%),
      #f0f2f5;
  }
}

.fade-transform-leave-active,
.fade-transform-enter-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.fade-transform-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
