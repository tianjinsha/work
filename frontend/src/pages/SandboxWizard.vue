<template>
  <div class="sandbox-wizard">
    <!-- 步骤指示器 -->
    <div class="wizard-steps">
      <div class="step-item" :class="{ active: step === 1, completed: step > 1 }">
        <div class="step-number">1</div>
        <div class="step-label">上传数据</div>
      </div>
      <div class="step-connector" :class="{ active: step >= 2 }"></div>
      <div class="step-item" :class="{ active: step === 2, completed: step > 2 }">
        <div class="step-number">2</div>
        <div class="step-label">选择模板</div>
      </div>
      <div class="step-connector" :class="{ active: step >= 3 }"></div>
      <div class="step-item" :class="{ active: step === 3, completed: step > 3 }">
        <div class="step-number">3</div>
        <div class="step-label">提交执行</div>
      </div>
    </div>

    <!-- 步骤内容区域 -->
    <div class="wizard-content">
      <!-- 步骤1: 上传数据 -->
      <div v-if="step === 1" class="step-content">
        <div class="step-header">
          <h2>上传数据</h2>
          <p class="step-description">请上传CSV格式的企业数据文件，数据将在可信执行环境中处理</p>
        </div>

        <div class="compliance-notice">
          <div class="notice-item">
            <el-icon><Check /></el-icon>
            <span>数据可用不可见－原始数据不出域</span>
          </div>
          <div class="notice-item">
            <el-icon><Check /></el-icon>
            <span>最小化原则－仅计算必要字段</span>
          </div>
          <div class="notice-item">
            <el-icon><Check /></el-icon>
            <span>全程留痕－所有操作可追溯</span>
          </div>
        </div>

        <div class="upload-section">
          <el-upload
            drag
            :limit="1"
            :auto-upload="false"
            :before-upload="beforeUpload"
            :on-change="onFileChange"
            accept=".csv"
            class="upload-area"
          >
            <div class="upload-content">
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <div class="upload-text">
                <p>点击上传或拖拽文件到此区域</p>
                <p class="upload-hint">支持 CSV 格式，文件大小不超过 100MB</p>
              </div>
            </div>
          </el-upload>

          <div v-if="uploadedFile" class="file-info">
            <el-icon><Document /></el-icon>
            <div class="file-details">
              <span class="file-name">{{ uploadedFile.name }}</span>
              <span class="file-size">{{ sizeText }}</span>
            </div>
            <el-icon class="success-icon"><SuccessFilled /></el-icon>
          </div>
        </div>

        <div class="wizard-actions">
          <div></div>
          <el-button 
            type="primary" 
            size="large" 
            @click="goNext" 
            :disabled="!uploadedFile"
            class="next-button"
          >
            下一步
          </el-button>
        </div>
      </div>

      <!-- 步骤2: 选择模板 -->
      <div v-else-if="step === 2" class="step-content">
        <div class="step-header">
          <h2>选择联合计算模板</h2>
          <p class="step-description">选择适合您业务场景的隐私计算模板</p>
        </div>

        <div class="template-selection">
          <div 
            v-for="t in templates" 
            :key="t.id" 
            class="template-card"
            :class="{ selected: selectedTemplateId === t.id }"
            @click="select(t.id)"
          >
            <div class="template-icon">
              <el-icon v-if="t.id === 1"><TrendCharts /></el-icon>
              <el-icon v-if="t.id === 2"><Warning /></el-icon>
              <el-icon v-if="t.id === 3"><DataAnalysis /></el-icon>
            </div>
            <h3 class="template-name">{{ t.name }}</h3>
            <p class="template-description">{{ t.description }}</p>
            <div class="selection-indicator">
              <el-icon v-if="selectedTemplateId === t.id"><Select /></el-icon>
            </div>
          </div>
        </div>

        <div class="wizard-actions">
          <el-button @click="prev" size="large">上一步</el-button>
          <el-button 
            type="primary" 
            size="large" 
            @click="goNext"
            class="next-button"
          >
            下一步
          </el-button>
        </div>
      </div>

      <!-- 步骤3: 提交执行 -->
      <div v-else class="step-content">
        <div class="step-header">
          <h2>提交执行</h2>
        </div>

        <div class="compliance-notice">
          <div class="notice-item">
            <el-icon><InfoFilled /></el-icon>
            <span>任务将在可信执行环境(TEE)中运行，原始数据不会离开您的控制域，计算完成后仅返回结果摘要。</span>
          </div>
        </div>

        <div class="confirmation-section">
          <div class="confirmation-card">
            <h3>确认并提交</h3>
            <div class="confirmation-details">
              <div class="detail-item">
                <span class="label">文件：</span>
                <span class="value">{{ uploadedFile?.name }}</span>
              </div>
              <div class="detail-item">
                <span class="label">模板：</span>
                <span class="value">{{ selectedTemplate?.name }}</span>
              </div>
              <div class="detail-item">
                <span class="label">预计时间：</span>
                <span class="value">约30秒</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 执行状态 -->
        <div v-if="execution" class="execution-status">
          <div v-if="execution.status === 'running'" class="status-running">
            <div class="loading-spinner">
              <el-icon class="spinning"><Loading /></el-icon>
            </div>
            <h3>任务执行中...</h3>
            <p>正在安全计算环境中处理数据</p>
          </div>

          <div v-else-if="execution.status === 'completed'" class="status-completed">
            <div class="success-icon">
              <el-icon><SuccessFilled /></el-icon>
            </div>
            <h3>计算完成！</h3>
            <p class="completion-text">仅结果出域，原始数据已安全销毁</p>
            
            <div class="result-summary">
              <h4>计算结果摘要</h4>
              <div class="result-grid">
                <div class="result-item">
                  <span class="result-label">处理记录数</span>
                  <span class="result-value">{{ execution.summary.records_processed }}条</span>
                </div>
                <div class="result-item">
                  <span class="result-label">匹配命中率</span>
                  <span class="result-value">{{ execution.summary.match_rate }}%</span>
                </div>
                <div class="result-item">
                  <span class="result-label">风险企业数</span>
                  <span class="result-value">{{ execution.summary.risk_company_count }}家</span>
                </div>
                <div class="result-item">
                  <span class="result-label">计算耗时</span>
                  <span class="result-value">{{ execution.summary.duration_sec }}秒</span>
                </div>
              </div>
            </div>

            <el-button 
              type="primary" 
              size="large" 
              @click="download"
              class="download-button"
            >
              <el-icon><Download /></el-icon>
              下载结果文件
            </el-button>
          </div>
        </div>

        <div class="wizard-actions">
          <el-button :disabled="!!execution" @click="prev" size="large">上一步</el-button>
          <el-button 
            type="primary" 
            size="large" 
            :loading="loading" 
            @click="submit"
            :disabled="!!execution"
            class="submit-button"
          >
            <el-icon v-if="!loading"><Promotion /></el-icon>
            {{ loading ? '提交中...' : '提交执行' }}
          </el-button>
        </div>
      </div>
    </div>

    <!-- 错误提示 -->
    <div v-if="error" class="error-message">
      <el-alert :title="error" type="error" show-icon />
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAppStore } from '../store/index.js'
import { storeToRefs } from 'pinia'
import { getTemplates, uploadFile, submitExecution, getExecution, downloadResult } from '../api/index.js'
import { 
  Check, 
  UploadFilled, 
  Document, 
  SuccessFilled, 
  TrendCharts, 
  Warning, 
  DataAnalysis, 
  Select, 
  Loading, 
  Download, 
  Promotion,
  InfoFilled 
} from '@element-plus/icons-vue'

const store = useAppStore()
const { wizardStep, uploadedFile, selectedTemplateId, execution, loading, error, traceId } = storeToRefs(store)
const step = computed(() => wizardStep.value)
const sizeText = computed(() => uploadedFile.value ? `${(uploadedFile.value.size/1024/1024).toFixed(2)}MB 已上传` : '')
const templates = ref([])
const selectedTemplate = computed(() => templates.value.find(x => x.id === selectedTemplateId.value))

function select(id) { store.setTemplate(id) }
function prev() { store.prevStep() }

async function goNext() { 
  if (step.value === 1) { 
    const r = await uploadFile(traceId.value, uploadedFile.value); 
    store.setUploadedFile({ name: r.filename, size: r.size, serverPath: r.path }) 
  } 
  store.nextStep() 
}

function beforeUpload(file) { 
  const isCsv = file.name.toLowerCase().endsWith('.csv'); 
  const okSize = file.size <= 100 * 1024 * 1024; 
  if (!isCsv) { 
    store.setError('仅支持CSV文件'); 
    return false 
  } 
  if (!okSize) { 
    store.setError('文件大小不得超过100MB'); 
    return false 
  } 
  store.setError(''); 
  return true 
}

function onFileChange(file) { store.setUploadedFile(file.raw) }

async function submit() { 
  try { 
    store.setLoading(true); 
    const r = await submitExecution({ 
      trace_id: traceId.value, 
      template_id: selectedTemplateId.value, 
      upload_filename: uploadedFile.value.name 
    }); 
    store.setExecution(r); 
    poll(r.id) 
  } catch(_e) { 
    store.setError('提交失败'); 
  } finally { 
    store.setLoading(false) 
  } 
}

async function poll(id) { 
  const t = setInterval(async () => { 
    const r = await getExecution(id); 
    store.setExecution(r); 
    if (r.status === 'completed' || r.status === 'failed') clearInterval(t) 
  }, 1500) 
}

async function download() { 
  const blob = await downloadResult(execution.value.id).then(r => r.data); 
  const url = URL.createObjectURL(blob); 
  const a = document.createElement('a'); 
  a.href = url; 
  a.download = 'result.csv'; 
  a.click(); 
  URL.revokeObjectURL(url) 
}

onMounted(async () => { 
  const r = await getTemplates(); 
  templates.value = r.templates 
})
</script>

<style scoped>
.sandbox-wizard {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px;
  background: #fff;
  min-height: calc(100vh - 80px);
}

/* 步骤指示器样式 */
.wizard-steps {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 40px;
  position: relative;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 2;
}

.step-number {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 16px;
  margin-bottom: 8px;
  border: 2px solid #dcdfe6;
  background: #fff;
  color: #c0c4cc;
  transition: all 0.3s ease;
}

.step-item.active .step-number {
  border-color: var(--brand-blue);
  background: var(--brand-blue);
  color: #fff;
}

.step-item.completed .step-number {
  border-color: var(--brand-blue);
  background: var(--brand-blue);
  color: #fff;
}

.step-label {
  font-size: 14px;
  color: #c0c4cc;
  font-weight: 500;
}

.step-item.active .step-label {
  color: var(--brand-blue);
}

.step-item.completed .step-label {
  color: var(--brand-blue);
}

.step-connector {
  flex: 1;
  height: 2px;
  background: #dcdfe6;
  margin: 0 20px;
  position: relative;
  top: -20px;
  transition: all 0.3s ease;
}

.step-connector.active {
  background: var(--brand-blue);
}

/* 步骤内容样式 */
.step-content {
  max-width: 900px;
  margin: 0 auto;
}

.step-header {
  text-align: center;
  margin-bottom: 40px;
}

.step-header h2 {
  color: #1a237e;
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
}

.step-description {
  color: #666;
  font-size: 14px;
  margin: 0;
}

/* 合规提示样式 */
.compliance-notice {
  background: #fffbe6;
  border: 1px solid #ffe58f;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 32px;
}

.notice-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  color: #614700;
  font-size: 14px;
}

.notice-item:last-child {
  margin-bottom: 0;
}

.notice-item .el-icon {
  margin-right: 8px;
  color: #faad14;
}

/* 上传区域样式 */
.upload-area {
  margin-bottom: 20px;
}

.upload-area :deep(.el-upload-dragger) {
  width: 100%;
  height: 200px;
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.upload-area :deep(.el-upload-dragger:hover) {
  border-color: var(--brand-blue);
}

.upload-content {
  text-align: center;
}

.upload-icon {
  font-size: 48px;
  color: #c0c4cc;
  margin-bottom: 16px;
}

.upload-text p {
  margin: 0;
  font-size: 16px;
  color: #606266;
}

.upload-hint {
  font-size: 14px;
  color: #909399;
  margin-top: 8px;
}

/* 文件信息样式 */
.file-info {
  display: flex;
  align-items: center;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.file-info .el-icon {
  font-size: 24px;
  color: #28a745;
  margin-right: 12px;
}

.file-details {
  flex: 1;
}

.file-name {
  display: block;
  font-weight: 500;
  color: #333;
  margin-bottom: 4px;
}

.file-size {
  font-size: 12px;
  color: #666;
}

.success-icon {
  color: #28a745;
}

/* 模板选择样式 */
.template-selection {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.template-card {
  border: 2px solid #e8e8e8;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  background: #fff;
}

.template-card:hover {
  border-color: var(--brand-blue);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.template-card.selected {
  border-color: var(--brand-blue);
  background: #f0f7ff;
}

.template-icon {
  font-size: 48px;
  color: var(--brand-blue);
  margin-bottom: 16px;
}

.template-name {
  font-size: 18px;
  font-weight: 600;
  color: #1a237e;
  margin: 0 0 12px 0;
}

.template-description {
  color: #666;
  font-size: 14px;
  line-height: 1.5;
  margin: 0;
}

.selection-indicator {
  position: absolute;
  top: 12px;
  right: 12px;
  color: var(--brand-blue);
}

/* 确认区域样式 */
.confirmation-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 32px;
}

.confirmation-card h3 {
  margin: 0 0 20px 0;
  color: #1a237e;
  font-size: 18px;
}

.confirmation-details {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.detail-item {
  display: flex;
  align-items: center;
}

.label {
  font-weight: 500;
  color: #666;
  min-width: 80px;
}

.value {
  color: #333;
  font-weight: 500;
}

/* 执行状态样式 */
.execution-status {
  margin-bottom: 32px;
}

.status-running,
.status-completed {
  text-align: center;
  padding: 40px 20px;
}

.loading-spinner {
  margin-bottom: 20px;
}

.spinning {
  animation: spin 1s linear infinite;
  font-size: 48px;
  color: var(--brand-blue);
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.status-running h3 {
  color: var(--brand-blue);
  margin: 0 0 8px 0;
}

.status-running p {
  color: #666;
  margin: 0;
}

.success-icon {
  font-size: 64px;
  color: #52c41a;
  margin-bottom: 20px;
}

.status-completed h3 {
  color: #52c41a;
  margin: 0 0 8px 0;
}

.completion-text {
  color: #666;
  margin-bottom: 32px;
}

.result-summary {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  margin: 24px 0;
  border: 1px solid #e8e8e8;
}

.result-summary h4 {
  margin: 0 0 20px 0;
  color: #1a237e;
  text-align: center;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 20px;
}

.result-item {
  text-align: center;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 6px;
}

.result-label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.result-value {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #1a237e;
}

.download-button {
  margin-top: 20px;
}

/* 操作按钮区域 */
.wizard-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 24px;
  border-top: 1px solid #e8e8e8;
}

.next-button,
.submit-button {
  min-width: 120px;
}

/* 错误提示 */
.error-message {
  margin-top: 20px;
}


/* 沙箱向导页面特定样式补充 */
.wizard-steps {
  margin-bottom: 2rem;
}

.step-content {
  background: #fff;
  border-radius: 8px;
  padding: 2rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

</style>
