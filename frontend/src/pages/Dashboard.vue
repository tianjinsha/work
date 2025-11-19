<template>
  <div class="dashboard-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <p class="page-description" style="font-size: 16px;">系统概览与关键指标监控</p>
    </div>

    <!-- 概览卡片区域 -->
    <div class="overview-cards">
      <!-- 本月报告生成 -->
      <el-card shadow="hover" class="stat-card">
        <div class="card-content">
          <div class="card-icon report-icon">
            <el-icon><Document /></el-icon>
          </div>
          <div class="card-info">
            <div class="card-value">{{ overviewData.today_reports || 0 }}</div>
            <div class="card-label">本月报告生成</div>
          </div>
        </div>
      </el-card>

      <!-- 本月风险事件 -->
      <el-card shadow="hover" class="stat-card">
        <div class="card-content">
          <div class="card-icon risk-icon">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="card-info">
            <div class="card-value">{{ overviewData.today_risk_events || 0 }}</div>
            <div class="card-label">本月风险事件</div>
          </div>
        </div>
      </el-card>

      <!-- 监控规则 -->
      <el-card shadow="hover" class="stat-card">
        <div class="card-content">
          <div class="card-icon monitor-icon">
            <el-icon><Monitor /></el-icon>
          </div>
          <div class="card-info">
            <div class="card-value">{{ overviewData.active_monitor_rules || 0 }}</div>
            <div class="card-label">活跃监控规则</div>
          </div>
        </div>
      </el-card>

      <!-- 企业总数 -->
      <el-card shadow="hover" class="stat-card">
        <div class="card-content">
          <div class="card-icon company-icon">
            <el-icon><OfficeBuilding /></el-icon>
          </div>
          <div class="card-info">
            <div class="card-value">{{ overviewData.total_companies || 0 }}</div>
            <div class="card-label">企业总数</div>
          </div>
        </div>
      </el-card>
    </div>



    <!-- 最近活动和快速操作 -->
    <div class="bottom-section">
      <el-row :gutter="20">
        <!-- 最近活动 -->
        <el-col :span="12">
          <el-card shadow="never" class="activity-card">
            <template #header>
              <div class="card-header">
                <span>最近活动</span>
                <el-button link @click="viewAllActivities">查看全部</el-button>
              </div>
            </template>
            <div class="activity-list">
              <div 
                v-for="activity in recentActivities" 
                :key="activity.id" 
                class="activity-item"
              >
                <div class="activity-avatar">
                  <el-avatar :size="32" :style="{ backgroundColor: getAvatarColor(activity.user_email) }">
                    {{ activity.user_email ? activity.user_email[0].toUpperCase() : 'U' }}
                  </el-avatar>
                </div>
                <div class="activity-content">
                  <div class="activity-title">{{ activity.title }}</div>
                  <div class="activity-time">{{ formatTime(activity.created_at) }}</div>
                </div>
              </div>
              <div v-if="recentActivities.length === 0" class="empty-state">
                暂无活动记录
              </div>
            </div>
          </el-card>
        </el-col>

        <!-- 快速操作 -->
        <el-col :span="12">
          <el-card shadow="never" class="quick-actions-card">
            <template #header>
              <div class="card-header">
                <span>快速操作</span>
              </div>
            </template>
            <div class="quick-actions">
              <el-button 
                type="primary" 
                class="action-btn" 
                @click="showQuickReportDialog"
              >
                <el-icon><DocumentAdd /></el-icon>
                快速生成报告
              </el-button>
              
              <el-button 
                class="action-btn" 
                @click="$router.push('/console/search')"
              >
                <el-icon><Search /></el-icon>
                企业搜索
              </el-button>
              
              <el-button 
                class="action-btn" 
                @click="$router.push('/console/reports')"
              >
                <el-icon><Files /></el-icon>
                查看报告集
              </el-button>
              
              <el-button 
                class="action-btn" 
                @click="$router.push('/console/insight')"
              >
                <el-icon><Monitor /></el-icon>
                风险监控
              </el-button>
            </div>

            <!-- 快速生成报告对话框 -->
            <el-dialog
              v-model="showQuickReportDialogFlag"
              title="快速生成报告"
              width="400px"
            >
              <el-form :model="quickReportForm" label-width="80px">
                <el-form-item label="企业名称">
                  <el-input 
                    v-model="quickReportForm.company_name" 
                    placeholder="输入企业名称"
                  />
                </el-form-item>
                <el-form-item label="报告类型">
                  <el-select 
                    v-model="quickReportForm.report_type" 
                    placeholder="选择报告类型"
                    style="width: 100%"
                  >
                    <el-option label="标准报告" value="STANDARD" />
                    <el-option label="详尽报告" value="DETAILED" />
                    <el-option label="法律报告" value="LEGAL" />
                  </el-select>
                </el-form-item>
              </el-form>
              <template #footer>
                <el-button @click="showQuickReportDialogFlag = false">取消</el-button>
                <el-button 
                  type="primary" 
                  :loading="generatingReport"
                  @click="handleQuickGenerateReport"
                >
                  生成报告
                </el-button>
              </template>
            </el-dialog>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Document,
  Warning,
  Monitor,
  OfficeBuilding,
  DocumentAdd,
  Search,
  Files
} from '@element-plus/icons-vue'

// API
import { getDashboardOverview, getDashboardCharts, quickGenerateReport } from '../api/index.js'

const router = useRouter()

// 响应式数据
const overviewData = ref({})
const chartsData = ref({})
const recentActivities = ref([])
const showQuickReportDialogFlag = ref(false)
const generatingReport = ref(false)
const loading = ref(false)

// 快速生成报告表单
const quickReportForm = ref({
  company_name: '',
  report_type: 'STANDARD'
})

// 方法
const loadDashboardData = async () => {
  loading.value = true
  try {
    console.log('开始加载仪表盘数据...')
    
    const [overviewResponse, chartsResponse] = await Promise.all([
      getDashboardOverview(),
      getDashboardCharts()
    ])
    
    console.log('概览数据:', overviewResponse)
    console.log('图表数据:', chartsResponse)
    
    overviewData.value = overviewResponse
    recentActivities.value = overviewResponse.recent_activities || []
    chartsData.value = chartsResponse
    
    // 等待 DOM 更新
    await nextTick()
    
    // 添加延迟确保 DOM 完全渲染
    setTimeout(() => {
      console.log('开始渲染图表...')
      console.log('图表渲染完成')
    }, 100)
    
  } catch (error) {
    console.error('加载仪表盘数据失败:', error)
    let errorMsg = '加载数据失败'
    
    if (error.response) {
      console.error('API 响应错误:', error.response)
      errorMsg += `: ${error.response.status} ${error.response.statusText}`
      
      if (error.response.data) {
        console.error('错误详情:', error.response.data)
        errorMsg += ` - ${error.response.data.detail || JSON.stringify(error.response.data)}`
      }
    } else if (error.message) {
      errorMsg += `: ${error.message}`
    }
    
    ElMessage.error(errorMsg)
  } finally {
    loading.value = false
  }
}

const showQuickReportDialog = () => {
  showQuickReportDialogFlag.value = true
  quickReportForm.value = {
    company_name: '',
    report_type: 'STANDARD'
  }
}

const handleQuickGenerateReport = async () => {
  if (!quickReportForm.value.company_name.trim()) {
    ElMessage.warning('请输入企业名称')
    return
  }
  
  generatingReport.value = true
  try {
    const response = await quickGenerateReport(quickReportForm.value)
    ElMessage.success('报告生成任务已提交')
    showQuickReportDialogFlag.value = false
    // 刷新数据
    loadDashboardData()
  } catch (error) {
    console.error('快速生成报告失败:', error)
    ElMessage.error('生成报告失败')
  } finally {
    generatingReport.value = false
  }
}

const viewAllActivities = () => {
  router.push('/console/audit')
}

const refreshDashboard = () => {
  loadDashboardData()
  ElMessage.success('数据已刷新')
}

const getAvatarColor = (email) => {
  const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399']
  if (!email) return colors[0]
  const index = email.charCodeAt(0) % colors.length
  return colors[index]
}

const formatTime = (timeString) => {
  if (!timeString) return ''
  return new Date(timeString).toLocaleString('zh-CN')
}

// 生命周期
onMounted(() => {
  loadDashboardData()
})

onUnmounted(() => {
})
</script>
// ... existing code ...
vue
// ... existing code ...
<style scoped>
.dashboard-page {
  padding: 24px;
  background: #f5f7fa;
  min-height: 100%;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0 0 8px 0;
  color: #1a237e;
  font-size: 24px;
  font-weight: 600;
}

.page-description {
  margin: 0;
  color: #666;
  font-size: 14px;
}

/* 概览卡片样式 */
.overview-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  border-radius: 8px;
  border: none;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-content {
  display: flex;
  align-items: center;
  padding: 16px;
}

.card-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  font-size: 24px;
  color: white;
}

.report-icon { background: #409EFF; }
.risk-icon { background: #F56C6C; }
.monitor-icon { background: #E6A23C; }
.company-icon { background: #67C23A; }

.card-value {
  font-size: 28px;
  font-weight: 600;
  color: #1a237e;
  line-height: 1;
}

.card-label {
  color: #666;
  font-size: 14px;
  margin-top: 4px;
}

/* 底部区域样式 */
.bottom-section {
  margin-bottom: 24px;
}

.activity-card,
.quick-actions-card {
  border-radius: 8px;
  border: none;
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.activity-list {
  max-height: 400px;
  overflow-y: auto;
}

.activity-item {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-avatar {
  margin-right: 12px;
}

.activity-content {
  flex: 1;
}

.activity-title {
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
}

.activity-time {
  font-size: 12px;
  color: #999;
}

.empty-state {
  text-align: center;
  color: #999;
  padding: 40px 0;
}

.quick-actions {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.action-btn {
  width: 100%;
  height: 48px;
  justify-content: flex-start;
  padding-left: 16px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .overview-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .overview-cards {
    grid-template-columns: 1fr;
  }
  
  .dashboard-page {
    padding: 16px;
  }
}
</style>