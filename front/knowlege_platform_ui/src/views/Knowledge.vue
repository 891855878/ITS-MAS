<template>
  <div class="knowledge-container">
    <div class="page-header">
      <div class="header-content">
        <div class="header-tag">KNOWLEDGE</div>
        <h2 class="page-title">知识库管理</h2>
        <p class="page-subtitle">上传和管理您的知识库文档，支持 TXT、Markdown、PDF 等格式</p>
      </div>
      <div class="header-stats">
        <div class="stat-item">
          <div class="stat-icon">
            <el-icon><Document /></el-icon>
          </div>
          <div class="stat-body">
            <span class="stat-value">{{ uploadHistory.length }}</span>
            <span class="stat-label">上传记录</span>
          </div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-icon">
            <el-icon><UploadFilled /></el-icon>
          </div>
          <div class="stat-body">
            <span class="stat-value">{{ uploadedCount }}</span>
            <span class="stat-label">成功上传</span>
          </div>
        </div>
      </div>
    </div>

    <div class="upload-card">
      <div class="upload-card-inner">
        <div class="upload-header">
          <div class="upload-header-icon">
            <el-icon><UploadFilled /></el-icon>
          </div>
          <div class="upload-header-text">
            <span class="upload-header-title">上传文件</span>
            <span class="upload-header-desc">拖拽或选择文件添加到知识库</span>
          </div>
        </div>
        <el-upload
          class="custom-upload"
          drag
          action=""
          :http-request="handleUpload"
          multiple
          :show-file-list="false"
        >
          <div class="upload-content">
            <div class="upload-icon-wrapper">
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
            </div>
            <div class="upload-text">
              拖拽文件到此处，或 <em>点击选择文件</em>
            </div>
            <div class="upload-tip">
              支持 .txt、.md、.pdf 格式文件
            </div>
          </div>
        </el-upload>
      </div>
    </div>

    <div v-if="uploading" class="upload-progress-card">
      <div class="progress-header">
        <el-icon class="spin"><Loading /></el-icon>
        <div class="progress-info">
          <span class="progress-filename">{{ uploadingFileName }}</span>
          <span class="progress-status">正在上传...</span>
        </div>
        <span class="progress-percent">{{ Math.round(uploadProgress) }}%</span>
      </div>
      <el-progress :percentage="uploadProgress" :stroke-width="4" :show-text="false" color="#2563eb" />
    </div>

    <div v-if="uploadHistory.length > 0" class="history-section">
      <div class="section-header">
        <div class="section-header-left">
          <el-icon><List /></el-icon>
          <h3>上传记录</h3>
          <span class="section-count">{{ uploadHistory.length }} 项</span>
        </div>
        <el-button text size="small" class="clear-btn" @click="uploadHistory = []">
          <el-icon><Delete /></el-icon> 清空记录
        </el-button>
      </div>
      <div class="history-table-wrapper">
        <el-table
          :data="uploadHistory"
          style="width: 100%"
          :header-cell-style="{ background: '#f8fafc', color: '#64748b', borderColor: '#e2e8f0', fontWeight: 600, fontSize: '12px', letterSpacing: '0.3px' }"
          :cell-style="{ background: 'transparent', color: '#334155', borderColor: '#f1f5f9' }"
        >
          <el-table-column prop="fileName" label="文件名" min-width="260">
            <template #default="scope">
              <div class="file-cell">
                <div class="file-icon">
                  <el-icon><Document /></el-icon>
                </div>
                <span class="file-name">{{ scope.row.fileName }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="chunks" label="新增切片数" width="130" align="center">
            <template #default="scope">
              <span class="chunks-badge">{{ scope.row.chunks }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="110" align="center">
            <template #default="scope">
              <el-tag
                :type="scope.row.status === 'success' ? 'success' : 'danger'"
                effect="light"
                round
                size="small"
              >
                {{ scope.row.status === 'success' ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="message" label="信息" min-width="200" />
          <el-table-column prop="time" label="时间" width="180" align="center" />
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { UploadFilled, Document, Delete, List, Loading } from '@element-plus/icons-vue'
import { uploadFile } from '@/api/knowledge'
import { ElMessage } from 'element-plus'

const uploadHistory = ref([])
const uploading = ref(false)
const uploadingFileName = ref('')
const uploadProgress = ref(0)

const uploadedCount = computed(() => uploadHistory.value.filter(i => i.status === 'success').length)

const handleUpload = async (options) => {
  const { file } = options
  const formData = new FormData()
  formData.append('file', file)

  uploading.value = true
  uploadingFileName.value = file.name
  uploadProgress.value = 0

  const progressTimer = setInterval(() => {
    if (uploadProgress.value < 90) {
      uploadProgress.value += Math.random() * 15
    }
  }, 300)

  try {
    const res = await uploadFile(formData)
    clearInterval(progressTimer)
    uploadProgress.value = 100

    uploadHistory.value.unshift({
      fileName: res.file_name,
      chunks: res.chunks_added,
      status: res.status,
      message: res.message,
      time: new Date().toLocaleString()
    })
    ElMessage.success(`文件 ${file.name} 上传成功`)

    setTimeout(() => {
      uploading.value = false
      uploadProgress.value = 0
    }, 500)
  } catch (error) {
    clearInterval(progressTimer)
    uploadProgress.value = 0
    uploading.value = false

    uploadHistory.value.unshift({
      fileName: file.name,
      chunks: 0,
      status: 'error',
      message: error.message || '上传失败',
      time: new Date().toLocaleString()
    })
    ElMessage.error(`文件 ${file.name} 上传失败`)
  }
}
</script>

<style lang="scss" scoped>
.knowledge-container {
  max-width: 960px;
  margin: 0 auto;
  padding-bottom: 40px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;

  .header-content {
    .header-tag {
      font-size: 10px;
      font-weight: 700;
      color: #2563eb;
      letter-spacing: 1.5px;
      margin-bottom: 8px;
    }

    .page-title {
      font-size: 22px;
      font-weight: 600;
      color: #0f172a;
      margin: 0 0 6px 0;
    }

    .page-subtitle {
      color: #64748b;
      font-size: 14px;
      margin: 0;
      line-height: 1.5;
    }
  }

  .header-stats {
    display: flex;
    align-items: center;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 12px 20px;
    gap: 16px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);

    .stat-item {
      display: flex;
      align-items: center;
      gap: 12px;

      .stat-icon {
        width: 38px;
        height: 38px;
        background: #eef2ff;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #2563eb;
        font-size: 18px;
      }

      .stat-body {
        display: flex;
        flex-direction: column;

        .stat-value {
          font-size: 20px;
          font-weight: 700;
          color: #0f172a;
          line-height: 1.2;
        }

        .stat-label {
          font-size: 11px;
          color: #94a3b8;
          margin-top: 2px;
        }
      }
    }

    .stat-divider {
      width: 1px;
      height: 36px;
      background: #e2e8f0;
    }
  }
}

.upload-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
  transition: box-shadow 0.2s ease;

  &:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
  }

  .upload-card-inner {
    padding: 20px;

    .upload-header {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 16px;
      padding-bottom: 16px;
      border-bottom: 1px solid #f1f5f9;

      .upload-header-icon {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 20px;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.2);
      }

      .upload-header-text {
        display: flex;
        flex-direction: column;

        .upload-header-title {
          font-size: 15px;
          font-weight: 600;
          color: #0f172a;
        }

        .upload-header-desc {
          font-size: 12px;
          color: #94a3b8;
          margin-top: 2px;
        }
      }
    }

    :deep(.custom-upload) {
      display: block;

      .el-upload {
        width: 100%;
      }

      .el-upload-dragger {
        width: 100%;
        height: auto;
        padding: 32px 20px;
        background: #fafbfc;
        border: 2px dashed #d0d5dd;
        border-radius: 12px;
        transition: all 0.3s ease;

        &:hover {
          border-color: #2563eb;
          background: #f8faff;
          transform: translateY(-1px);
        }
      }

      .upload-content {
        text-align: center;

        .upload-icon-wrapper {
          width: 52px;
          height: 52px;
          margin: 0 auto 14px;
          background: #eef2ff;
          border-radius: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.3s ease;

          .upload-icon {
            font-size: 26px;
            color: #2563eb;
          }
        }

        .upload-text {
          color: #475569;
          font-size: 14px;
          margin-bottom: 6px;

          em {
            color: #2563eb;
            font-style: normal;
            font-weight: 600;
          }
        }

        .upload-tip {
          color: #94a3b8;
          font-size: 12px;
        }
      }
    }
  }
}

.upload-progress-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 16px 20px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);

  .progress-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 12px;

    .spin {
      animation: spin 1.5s linear infinite;
      color: #2563eb;
      font-size: 18px;
    }

    .progress-info {
      flex: 1;
      display: flex;
      flex-direction: column;

      .progress-filename {
        font-size: 13px;
        font-weight: 600;
        color: #1e293b;
      }

      .progress-status {
        font-size: 11px;
        color: #64748b;
        margin-top: 1px;
      }
    }

    .progress-percent {
      font-size: 14px;
      font-weight: 700;
      color: #2563eb;
      font-variant-numeric: tabular-nums;
    }
  }
}

.history-section {
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    .section-header-left {
      display: flex;
      align-items: center;
      gap: 8px;

      .el-icon {
        color: #2563eb;
        font-size: 18px;
      }

      h3 {
        color: #0f172a;
        margin: 0;
        font-size: 16px;
        font-weight: 600;
      }

      .section-count {
        font-size: 12px;
        color: #94a3b8;
        background: #f1f5f9;
        padding: 2px 10px;
        border-radius: 10px;
      }
    }

    .clear-btn {
      color: #94a3b8;
      font-size: 12px;

      &:hover {
        color: #ef4444;
      }
    }
  }

  .history-table-wrapper {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);

    :deep(.el-table) {
      --el-table-border-color: #f1f5f9;
      --el-table-header-bg-color: transparent;
      --el-table-row-hover-bg-color: #f8fafc;
      --el-table-tr-bg-color: transparent;
      --el-table-bg-color: transparent;
      border-radius: 12px;

      th.el-table__cell {
        text-transform: uppercase;
      }

      .el-table__body tr {
        transition: background-color 0.15s ease;
      }

      .el-table__empty-text {
        color: #94a3b8;
      }
    }

    .file-cell {
      display: flex;
      align-items: center;
      gap: 10px;

      .file-icon {
        width: 32px;
        height: 32px;
        background: #eef2ff;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #2563eb;
        font-size: 16px;
      }

      .file-name {
        font-weight: 500;
      }
    }

    .chunks-badge {
      background: #f1f5f9;
      color: #475569;
      padding: 2px 10px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 500;
    }
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
