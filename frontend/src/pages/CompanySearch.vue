<template>
  <div class="company-search-page">
    <!-- 搜索条件区域 -->
    <div class="search-section">
      <el-card shadow="never" class="search-card">
        <div class="search-form">
          <div class="form-row">
            <div class="form-item">
              <span class="form-label">企业名称/信用代码：</span>
              <el-input
                v-model="searchParams.keyword"
                placeholder="输入企业名称或统一社会信用代码"
                clearable
                style="width: 300px;"
                @keyup.enter="handleSearch"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>
            </div>
            
            <div class="form-item">
              <span class="form-label">地区：</span>
              <el-select
                v-model="searchParams.region"
                placeholder="选择地区"
                clearable
                style="width: 200px;"
              >
                <el-option label="全部地区" value="" />
                <el-option
                  v-for="region in regions"
                  :key="region"
                  :label="region"
                  :value="region"
                />
              </el-select>
            </div>
            
            <div class="form-item">
              <span class="form-label">行业：</span>
              <el-select
                v-model="searchParams.industry"
                placeholder="选择行业"
                clearable
                style="width: 200px;"
              >
                <el-option label="全部行业" value="" />
                <el-option
                  v-for="industry in industries"
                  :key="industry"
                  :label="industry"
                  :value="industry"
                />
              </el-select>
            </div>
          </div>
          
          <div class="form-row">
            <div class="form-item">
              <span class="form-label">信用评分：</span>
              <div class="score-range">
                <el-input-number
                  v-model="searchParams.min_score"
                  placeholder="最低"
                  :min="0"
                  :max="1000"
                  :controls="false"
                  style="width: 120px;"
                />
                <span class="range-separator">-</span>
                <el-input-number
                  v-model="searchParams.max_score"
                  placeholder="最高"
                  :min="0"
                  :max="1000"
                  :controls="false"
                  style="width: 120px;"
                />
              </div>
            </div>
            
            <div class="form-actions">
              <el-button @click="handleReset">重置</el-button>
              <el-button type="primary" @click="handleSearch" :loading="loading">
                <el-icon><Search /></el-icon>
                搜索
              </el-button>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 搜索结果区域 -->
    <div class="results-section">
      <el-card shadow="never">
        <template #header>
          <div class="table-header">
            <span>搜索结果</span>
            <div class="table-actions">
              <el-button @click="refreshData">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </div>
        </template>

        <!-- 企业列表表格 -->
        <el-table
          v-loading="loading"
          :data="companies"
          style="width: 100%;font-size: 16px;"
          empty-text="暂无数据"
          :row-style="{ height: '50px' }"
          :cell-style="{ padding: '20px 5px' }"
        >
          <el-table-column prop="name" label="企业名称" width="260" show-overflow-tooltip>
            <template #default="{ row }">
              <div class="company-name">
                <span class="name-text">{{ row.name }}</span>
              </div>
            </template>
          </el-table-column>
          
          <el-table-column prop="credit_code" label="统一社会信用代码" width="260" />
          
          <el-table-column prop="region" label="地区" width="120">
            <template #default="{ row }">
              <el-tag size="small">{{ row.region }}</el-tag>
            </template>
          </el-table-column>
          
          <el-table-column prop="industry" label="行业" width="80">
            <template #default="{ row }">
              <el-tag type="info" size="small">{{ row.industry }}</el-tag>
            </template>
          </el-table-column>
          
          <el-table-column prop="registered_capital" label="注册资本(万)" width="160" align="right">
            <template #default="{ row }">
              {{ row.registered_capital.toLocaleString() }}
            </template>
          </el-table-column>
          
          <el-table-column prop="credit_score" label="信用评分" width="160">
            <template #default="{ row }">
              <div class="score-display">
                <el-progress 
                  :percentage="Math.floor((row.credit_score / 1000) * 100)" 
                  :show-text="false"
                  :color="getScoreColor(row.credit_score)"
                  style="width: 60px; margin-right: 8px;"
                />
                <span class="score-value">{{ row.credit_score }}</span>
              </div>
            </template>
          </el-table-column>
          
          <el-table-column prop="status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag 
                :type="getStatusType(row.status)" 
                size="small"
              >
                {{ row.status }}
              </el-tag>
            </template>
          </el-table-column>
          
          <el-table-column label="操作" width="220" fixed="right">
            <template #default="{ row }">
              <el-button 
                link 
                type="primary" 
                size="small"
                style="color: white;font-size: 14px;"
                @click="handleViewReport(row)"
              >
                在线查看
              </el-button>
              <el-button 
                link 
                type="primary" 
                size="small"
                style="color: white;font-size: 14px;"
                @click="handleDownloadReport(row)"
              >
                下载报告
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

    <!-- 报告预览对话框 -->
    <el-dialog
      v-model="showReportDialog"
      title="企业信用报告"
      width="90%"
      top="5vh"
      class="report-dialog"
    >
      <div v-if="currentReport" class="report-content">
        <div class="report-header">
          <h2>{{ currentCompany?.name }} - 企业信用报告</h2>
          <p class="report-time">生成时间：{{ formatDate(currentReport.generated_at) }}</p>
        </div>
        
        <div class="report-sections">
          <!-- 企业基本信息 -->
          <div class="report-section">
            <h3>基本信息</h3>
            <el-row :gutter="20">
              <el-col :span="8">
                <div class="info-item">
                  <label>企业名称：</label>
                  <span>{{ currentCompany?.name }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>统一社会信用代码：</label>
                  <span>{{ currentCompany?.credit_code }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>注册地区：</label>
                  <span>{{ currentCompany?.region }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>所属行业：</label>
                  <span>{{ currentCompany?.industry }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>注册资本：</label>
                  <span>{{ currentCompany?.registered_capital?.toLocaleString() }} 万元</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>经营状态：</label>
                  <span>{{ currentCompany?.status }}</span>
                </div>
              </el-col>
            </el-row>
          </div>

          <!-- 信用评分 -->
          <div class="report-section">
            <h3>信用评分</h3>
            <div class="score-display-large">
              <div class="score-circle">
                <el-progress
                  type="circle"
                  :percentage="Math.floor((currentCompany?.credit_score / 1000) * 100)"
                  :color="getScoreColor(currentCompany?.credit_score)"
                  :width="120"
                />
                <div class="score-text">
                  <div class="score-value">{{ currentCompany?.credit_score }}</div>
                  <div class="score-label">信用评分</div>
                </div>
              </div>
              <div class="score-details">
                <div class="score-grade">
                  信用等级：{{ getScoreGrade(currentCompany?.credit_score) }}
                </div>
                <div class="score-description">
                  基于企业多维度数据综合评估
                </div>
              </div>
            </div>
          </div>

          <!-- 报告数据（模拟） -->
          <div class="report-section">
            <h3>报告详情</h3>
            <div v-if="currentReport.report_data" class="report-data">
              <!-- 基本信息 -->
              <div class="data-section">
                <h4>工商信息</h4>
                <el-row :gutter="20">
                  <el-col :span="12">
                    <div class="data-item">
                      <label>注册地址：</label>
                      <span>{{ currentReport.report_data.basic_info?.注册地址 || '暂无数据' }}</span>
                    </div>
                  </el-col>
                  <el-col :span="12">
                    <div class="data-item">
                      <label>成立日期：</label>
                      <span>{{ currentReport.report_data.basic_info?.成立日期 || '暂无数据' }}</span>
                    </div>
                  </el-col>
                  <el-col :span="12">
                    <div class="data-item">
                      <label>法定代表人：</label>
                      <span>{{ currentReport.report_data.basic_info?.法定代表人 || '暂无数据' }}</span>
                    </div>
                  </el-col>
                  <el-col :span="12">
                    <div class="data-item">
                      <label>经营范围：</label>
                      <span>{{ currentReport.report_data.basic_info?.经营范围 || '暂无数据' }}</span>
                    </div>
                  </el-col>
                </el-row>
              </div>

              <!-- 风险评估 -->
              <div class="data-section">
                <h4>风险评估</h4>
                <el-row :gutter="20">
                  <el-col :span="8">
                    <div class="risk-item">
                      <label>经营风险：</label>
                      <el-tag :type="getRiskTagType(currentReport.report_data.risk_assessment?.经营风险)">
                        {{ currentReport.report_data.risk_assessment?.经营风险 || '未知' }}
                      </el-tag>
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="risk-item">
                      <label>法律风险：</label>
                      <el-tag :type="getRiskTagType(currentReport.report_data.risk_assessment?.法律风险)">
                        {{ currentReport.report_data.risk_assessment?.法律风险 || '未知' }}
                      </el-tag>
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="risk-item">
                      <label>财务风险：</label>
                      <el-tag :type="getRiskTagType(currentReport.report_data.risk_assessment?.财务风险)">
                        {{ currentReport.report_data.risk_assessment?.财务风险 || '未知' }}
                      </el-tag>
                    </div>
                  </el-col>
                </el-row>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div v-else class="report-loading">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载报告中...</span>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showReportDialog = false">关闭</el-button>
          <el-button 
            type="primary" 
            @click="handleDownloadReport(currentCompany)"
            :loading="downloading"
          >
            <el-icon><Download /></el-icon>
            下载PDF报告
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
  Search, 
  Refresh, 
  Loading,
  Download
} from '@element-plus/icons-vue'

// API函数（需要添加到api/index.js中）
import { 
  searchCompanies, 
  getRegions, 
  getIndustries, 
  getCompanyReport,
  downloadCompanyReport
} from '../api/index.js'

// 响应式数据
const loading = ref(false)
const downloading = ref(false)
const showReportDialog = ref(false)
const companies = ref([])
const regions = ref([])
const industries = ref([])
const currentCompany = ref(null)
const currentReport = ref(null)

// 分页配置
const pagination = reactive({
  currentPage: 1,
  pageSize: 10,
  total: 0
})

// 搜索参数
const searchParams = reactive({
  keyword: '',
  region: '',
  industry: '',
  min_score: null,
  max_score: null
})

// 方法
const loadCompanies = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.currentPage,
      page_size: pagination.pageSize,
      ...searchParams
    }
    
    // 清理空值参数
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] == null) {
        delete params[key]
      }
    })
    
    const response = await searchCompanies(params)
    companies.value = response.companies
    pagination.total = response.total
  } catch (error) {
    console.error('加载企业列表失败:', error)
    ElMessage.error('加载企业列表失败')
  } finally {
    loading.value = false
  }
}

const loadRegions = async () => {
  try {
    const response = await getRegions()
    regions.value = response.regions
  } catch (error) {
    console.error('加载地区列表失败:', error)
  }
}

const loadIndustries = async () => {
  try {
    const response = await getIndustries()
    industries.value = response.industries
  } catch (error) {
    console.error('加载行业列表失败:', error)
  }
}

const handleSearch = () => {
  pagination.currentPage = 1
  loadCompanies()
}

const handleReset = () => {
  searchParams.keyword = ''
  searchParams.region = ''
  searchParams.industry = ''
  searchParams.min_score = null
  searchParams.max_score = null
  pagination.currentPage = 1
  loadCompanies()
}

const handleViewReport = async (company) => {
  try {
    currentCompany.value = company
    showReportDialog.value = true
    currentReport.value = null
    
    const response = await getCompanyReport(company.id)
    currentReport.value = response
  } catch (error) {
    console.error('加载报告失败:', error)
    ElMessage.error('加载报告失败')
  }
}

const handleDownloadReport = async (company) => {
  try {
    downloading.value = true
    const blob = await downloadCompanyReport(company.id)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${company.name}_信用报告.pdf`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
    ElMessage.success('报告下载开始')
  } catch (error) {
    console.error('下载报告失败:', error)
    ElMessage.error('下载报告失败')
  } finally {
    downloading.value = false
  }
}

const refreshData = () => {
  loadCompanies()
  ElMessage.success('数据已刷新')
}

const handleSizeChange = (newSize) => {
  pagination.pageSize = newSize
  pagination.currentPage = 1
  loadCompanies()
}

const handleCurrentChange = (newPage) => {
  pagination.currentPage = newPage
  loadCompanies()
}

const getScoreColor = (score) => {
  if (score >= 800) return '#67c23a'
  if (score >= 600) return '#e6a23c'
  return '#f56c6c'
}

const getScoreGrade = (score) => {
  if (score >= 900) return 'AAA'
  if (score >= 800) return 'AA'
  if (score >= 700) return 'A'
  if (score >= 600) return 'BBB'
  if (score >= 500) return 'BB'
  if (score >= 400) return 'B'
  return 'C'
}

const getStatusType = (status) => {
  const typeMap = {
    '存续': 'success',
    '注销': 'info',
    '吊销': 'danger'
  }
  return typeMap[status] || 'info'
}

const getRiskTagType = (risk) => {
  const typeMap = {
    '低': 'success',
    '中': 'warning',
    '高': 'danger'
  }
  return typeMap[risk] || 'info'
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}

// 生命周期
onMounted(() => {
  loadCompanies()
  loadRegions()
  loadIndustries()
})
</script>

<style scoped>
.company-search-page {
  padding: 24px;
  background: #f5f7fa;
  min-height: 100%;
}

.page-header {
  margin-bottom: 24px;
}

.search-section {
  margin-bottom: 24px;
}

.search-card {
  border: none;
}

.search-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-row {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.form-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.form-label {
  color: #606266;
  font-size: 14px;
  white-space: nowrap;
}

.score-range {
  display: flex;
  align-items: center;
  gap: 8px;
}

.range-separator {
  color: #c0c4cc;
  font-weight: 500;
}

.form-actions {
  margin-left: auto;
  display: flex;
  gap: 12px;
}

.results-section {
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

.company-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.name-text {
  font-weight: 500;
}

.score-display {
  display: flex;
  align-items: center;
  gap: 8px;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e8e8e8;
}

/* 报告对话框样式 */
.report-content {
  max-height: 70vh;
  overflow-y: auto;
  padding: 0 20px;
}

.report-header {
  text-align: center;
  margin-bottom: 32px;
  padding-bottom: 20px;
  border-bottom: 2px solid #e8e8e8;
}

.report-header h2 {
  margin: 0 0 8px 0;
  color: #1a237e;
  font-size: 24px;
}

.report-time {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.report-sections {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.report-section h3 {
  color: #1a237e;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
  font-size: 18px;
}

.report-section h4 {
  color: #333;
  margin: 0 0 12px 0;
  font-size: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  margin-bottom: 12px;
}

.info-item label {
  font-weight: 500;
  color: #666;
  margin-bottom: 4px;
  font-size: 14px;
}

.info-item span {
  color: #333;
  font-size: 14px;
}

.score-display-large {
  display: flex;
  align-items: center;
  gap: 40px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.score-circle {
  display: flex;
  align-items: center;
  gap: 20px;
}

.score-text {
  text-align: center;
}

.score-value {
  font-size: 16px;
  font-weight: 700;
  color: #1a237e;
  line-height: 1;
  min-width: 40px;
}

.score-label {
  font-size: 14px;
  color: #666;
  margin-top: 4px;
}

.score-details {
  flex: 1;
}

.score-grade {
  font-size: 18px;
  font-weight: 600;
  color: #1a237e;
  margin-bottom: 8px;
}

.score-description {
  color: #666;
  font-size: 14px;
}

.data-section {
  margin-bottom: 24px;
}

.data-item {
  display: flex;
  flex-direction: column;
  margin-bottom: 12px;
}

.data-item label {
  font-weight: 500;
  color: #666;
  margin-bottom: 4px;
  font-size: 14px;
}

.data-item span {
  color: #333;
  font-size: 14px;
}

.risk-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.risk-item label {
  font-weight: 500;
  color: #666;
  font-size: 14px;
}

.report-loading {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  color: #666;
  gap: 8px;
}

:deep(.report-dialog) {
  max-width: 1000px;
}

:deep(.report-dialog .el-dialog__body) {
  padding: 20px 0;
}

:deep(.report-dialog .el-dialog__footer) {
  border-top: 1px solid #e8e8e8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .form-row {
    flex-direction: column;
    align-items: stretch;
  }
  
  .form-item {
    flex-direction: column;
    align-items: stretch;
  }
  
  .form-label {
    margin-bottom: 8px;
  }
  
  .score-display-large {
    flex-direction: column;
    text-align: center;
  }
}
</style>