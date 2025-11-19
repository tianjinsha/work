<template>
  <div class="reports-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <p class="page-description" style="font-size: 16px">输出标准化与定制化的企业征信报告、行业对比报告</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="showCreateDialog = true">
          <el-icon><Plus /></el-icon>
          新建报告
        </el-button>
      </div>
    </div>

    <!-- 筛选条件 -->
    <div class="filters-section">
      <el-card shadow="never" class="filter-card">
        <div class="filter-row">
          <div class="filter-item">
            <span class="filter-label">企业名称：</span>
            <el-input
              v-model="filters.company_name"
              placeholder="输入企业名称"
              clearable
              style="width: 200px;"
              @change="handleFilter"
            />
          </div>
          <div class="filter-item">
            <span class="filter-label">报告类型：</span>
            <el-select
              v-model="filters.report_type"
              placeholder="选择报告类型"
              clearable
              @change="handleFilter"
            >
              <el-option label="法律" value="法律" />
              <el-option label="对比" value="对比" />
              <el-option label="概要" value="概要" />
              <el-option label="详尽" value="详尽" />
              <el-option label="标准" value="标准" />
            </el-select>
          </div>
          <div class="filter-item">
            <span class="filter-label">状态：</span>
            <el-select
              v-model="filters.status"
              placeholder="选择状态"
              clearable
              @change="handleFilter"
            >
              <el-option label="生成中" value="生成中" />
              <el-option label="已完成" value="已完成" />
              <el-option label="生成失败" value="生成失败" />
            </el-select>
          </div>
          <div class="filter-actions">
            <el-button @click="resetFilters">重置</el-button>
            <el-button type="primary" @click="handleFilter">查询</el-button>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 报告列表 -->
    <div class="reports-content">
      <el-card shadow="never">
        <template #header>
          <div class="table-header">
            <span>报告列表</span>
            <div class="table-actions">
              <el-button 
                :disabled="selectedReports.length === 0" 
                @click="handleBatchGenerate"
              >
                批量生成
              </el-button>
              <el-button @click="refreshReports">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </div>
        </template>

        <el-table
          v-loading="loading"
          :data="reports"
          style="width: 100%"
          :row-style="{ height: '50px' }"
          :cell-style="{ padding: '20px 5px' }"
          @selection-change="handleSelectionChange"
        >
          <el-table-column type="selection" width="55" />
          <el-table-column prop="name" label="报告名称" min-width="180">
            <template #default="{ row }">
              <div class="report-name">
                <span class="name-text">{{ row.name }}</span>
                <el-tag 
                  v-if="row.status === '生成中'" 
                  type="warning" 
                  size="small"
                >
                  生成中
                </el-tag>
                <el-tag 
                  v-else-if="row.status === '已完成'" 
                  type="success" 
                  size="small"
                >
                  已完成
                </el-tag>
                <el-tag 
                  v-else 
                  type="danger" 
                  size="small"
                >
                  生成失败
                </el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="company_name" label="企业名称" min-width="200" />
          <el-table-column prop="report_type" label="报告类型" width="120">
            <template #default="{ row }">
              <el-tag :type="getReportTypeTagType(row.report_type)">
                {{ row.report_type }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column prop="generated_at" label="生成时间" width="180">
            <template #default="{ row }">
              {{ row.generated_at ? formatDate(row.generated_at) : '-' }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button 
                link 
                type="primary" 
                size="small" 
                :disabled="row.status !== '已完成'"
                style="color: white;font-size: 14px;"
                @click="handlePreview(row)"
              >
                预览
              </el-button>
              <el-button 
                link 
                type="primary" 
                size="small" 
                :disabled="row.status !== '已完成'"
                style="color: white;font-size: 14px;"
                @click="handleDownload(row, 'pdf')"
              >
                下载PDF
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="pagination.currentPage"
            v-model:page-size="pagination.pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </el-card>
    </div>

    <!-- 创建报告对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      title="新建征信报告"
      width="500px"
      :before-close="handleCloseCreateDialog"
    >
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-width="100px"
      >
        <el-form-item label="企业名称" prop="company_name">
          <el-input
            v-model="createForm.company_name"
            placeholder="请输入企业名称"
            clearable
          />
        </el-form-item>
        <el-form-item label="报告类型" prop="report_type">
          <el-select
            v-model="createForm.report_type"
            placeholder="请选择报告类型"
            style="width: 100%"
          >
            <el-option label="法律" value="法律" />
            <el-option label="对比" value="对比" />
            <el-option label="概要" value="概要" />
            <el-option label="详尽" value="详尽" />
            <el-option label="标准" value="标准" />
          </el-select>
        </el-form-item>
        <el-form-item label="模板数据" prop="template_data">
          <el-input
            v-model="createForm.template_data"
            type="textarea"
            :rows="3"
            placeholder="请输入定制化模板数据（JSON格式）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateDialog = false">取消</el-button>
          <el-button 
            type="primary" 
            :loading="creating" 
            @click="handleCreateReport"
          >
            创建
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 报告预览对话框 -->
    <el-dialog
      v-model="showPreviewDialog"
      title="报告预览"
      width="90%"
      top="5vh"
      class="preview-dialog"
    >
      <div v-if="previewContent" class="preview-content">
        <iframe
          :srcdoc="previewContent"
          style="width: 100%; height: 70vh; border: none;"
        ></iframe>
      </div>
      <div v-else class="preview-loading">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载中...</span>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showPreviewDialog = false">关闭</el-button>
          <el-button 
            type="primary" 
            style="font-size: 16px"
            @click="handleDownload(currentReport, 'pdf')"
          >
            下载PDF
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Plus, 
  Refresh, 
  Loading 
} from '@element-plus/icons-vue'
import { 
  getReports, 
  createReport, 
  previewReport, 
  downloadReport, 
  batchGenerateReports 
} from '../api/index.js'

// 响应式数据
const loading = ref(false)
const creating = ref(false)
const showCreateDialog = ref(false)
const showPreviewDialog = ref(false)
const reports = ref([])
const selectedReports = ref([])
const previewContent = ref('')
const currentReport = ref(null)

// 分页配置
const pagination = reactive({
  currentPage: 1,
  pageSize: 10,
  total: 0
})

// 筛选条件
const filters = reactive({
  company_name: '',
  report_type: '',
  status: ''
})

// 创建表单
const createForm = reactive({
  company_name: '',
  report_type: '',
  template_data: ''
})

const createFormRef = ref()
const createRules = {
  company_name: [
    { required: true, message: '请输入企业名称', trigger: 'blur' }
  ],
  report_type: [
    { required: true, message: '请选择报告类型', trigger: 'change' }
  ]
}

// 方法
const loadReports = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.currentPage - 1) * pagination.pageSize,
      limit: pagination.pageSize,
      ...filters
    }
    
    // 清理空值参数
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] == null) {
        delete params[key]
      }
    })
    
    const response = await getReports(params)
    reports.value = response.reports
    pagination.total = response.total
  } catch (error) {
    console.error('加载报告列表失败:', error)
    ElMessage.error('加载报告列表失败')
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  pagination.currentPage = 1
  loadReports()
}

const resetFilters = () => {
  Object.keys(filters).forEach(key => {
    filters[key] = ''
  })
  pagination.currentPage = 1
  loadReports()
}

const handleSelectionChange = (selection) => {
  selectedReports.value = selection
}

const handleBatchGenerate = async () => {
  if (selectedReports.value.length === 0) {
    ElMessage.warning('请选择要生成的报告')
    return
  }
  
  try {
    const reportIds = selectedReports.value
      .filter(report => report.status === '生成中')
      .map(report => report.id)
    
    if (reportIds.length === 0) {
      ElMessage.warning('选中的报告中没有处于"生成中"状态的报告')
      return
    }
    
    await batchGenerateReports({ report_ids: reportIds })
    ElMessage.success(`已提交 ${reportIds.length} 个报告生成任务`)
    loadReports()
  } catch (error) {
    console.error('批量生成失败:', error)
    ElMessage.error('批量生成失败')
  }
}

const refreshReports = () => {
  loadReports()
  ElMessage.success('刷新成功')
}

const handleCreateReport = async () => {
  if (!createFormRef.value) return
  
  await createFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    creating.value = true
    try {
      const payload = {
        company_name: createForm.company_name,
        report_type: createForm.report_type
      }
      
      // 如果有模板数据，尝试解析JSON
      if (createForm.template_data) {
        try {
          payload.template_data = JSON.parse(createForm.template_data)
        } catch (_e) {
          ElMessage.warning('模板数据不是有效的JSON格式，将忽略该字段')
        }
      }
      
      await createReport(payload)
      ElMessage.success('报告创建成功，正在后台生成中')
      showCreateDialog.value = false
      resetCreateForm()
      loadReports()
    } catch (error) {
      console.error('创建报告失败:', error)
      ElMessage.error('创建报告失败')
    } finally {
      creating.value = false
    }
  })
}

const handlePreview = async (report) => {
  if (report.status !== '已完成') {
    ElMessage.warning('报告尚未生成完成，无法预览')
    return
  }
  
  try {
    currentReport.value = report
    const response = await previewReport(report.id)
    previewContent.value = response.html_content
    showPreviewDialog.value = true
  } catch (error) {
    console.error('预览报告失败:', error)
    ElMessage.error('预览报告失败')
  }
}

const handleDownload = async (report, format) => {
  if (report.status !== '已完成') {
    ElMessage.warning('报告尚未生成完成，无法下载')
    return
  }
  
  try {
    const blob = await downloadReport(report.id, format)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${report.name}.${format}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
    ElMessage.success('下载开始')
  } catch (error) {
    console.error('下载报告失败:', error)
    ElMessage.error('下载报告失败')
  }
}

const handleCloseCreateDialog = () => {
  showCreateDialog.value = false
  resetCreateForm()
}

const resetCreateForm = () => {
  createForm.company_name = ''
  createForm.report_type = ''
  createForm.template_data = ''
  if (createFormRef.value) {
    createFormRef.value.clearValidate()
  }
}

const handleSizeChange = (newSize) => {
  pagination.pageSize = newSize
  pagination.currentPage = 1
  loadReports()
}

const handleCurrentChange = (newPage) => {
  pagination.currentPage = newPage
  loadReports()
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}

const getReportTypeTagType = (type) => {
  const typeMap = {
    '法律': '',
    '对比': 'success',
    '概要': 'info',
    '详尽': 'warning',
    '标准': 'primary'
  }
  return typeMap[type] || ''
}

// 生命周期
onMounted(() => {
  loadReports()
})
</script>

<style scoped>
.reports-page {
  padding: 24px;
  background: #f5f7fa;
  min-height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.header-content h1 {
  margin: 0 0 8px 0;
  color: #1a237e;
  font-size: 24px;
  font-weight: 600;
}

.page-description {
  margin: 6;
  color: #666;
  font-size: 16px;
}

.filters-section {
  margin-bottom: 24px;
}

.filter-card {
  border: none;
}

.filter-row {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-label {
  color: #606266;
  font-size: 16px;
  white-space: nowrap;
}

.filter-actions {
  margin-left: auto;
  display: flex;
  gap: 12px;
}

.reports-content {
  margin-bottom: 24px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-actions {
  display: flex;
  gap: 12px;
}

.report-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.name-text {
  font-weight: 500;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e8e8e8;
}

.preview-content {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
}

.preview-loading {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  color: #666;
  gap: 8px;
}

:deep(.preview-dialog) {
  max-width: 1200px;
}

:deep(.preview-dialog .el-dialog__body) {
  padding: 0;
}

:deep(.preview-dialog .el-dialog__footer) {
  border-top: 1px solid #e8e8e8;
}
</style>