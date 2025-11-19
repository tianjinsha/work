<template>
  <div class="risk-monitor">
    <!-- 风险统计概览 -->
    <div class="stats-overview">
      <div class="stat-card high-risk">
        <div class="stat-icon">⚠️</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.high_risk_count || 0 }}</div>
          <div class="stat-label">高风险</div>
        </div>
      </div>
      <div class="stat-card medium-risk">
        <div class="stat-icon">🔶</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.medium_risk_count || 0 }}</div>
          <div class="stat-label">中风险</div>
        </div>
      </div>
      <div class="stat-card low-risk">
        <div class="stat-icon">🔸</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.low_risk_count || 0 }}</div>
          <div class="stat-label">低风险</div>
        </div>
      </div>
      <div class="stat-card info">
        <div class="stat-icon">ℹ️</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.info_count || 0 }}</div>
          <div class="stat-label">提示信息</div>
        </div>
      </div>
    </div>

    <!-- 监控规则表格 -->
    <div class="table-panel">
      <div class="panel-header">
        <h3>监控规则</h3>
        <el-button type="primary" size="small" @click="showAddRuleDialog = true">
          新增规则
        </el-button>
      </div>
      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>规则名称</th>
              <th>监控事件</th>
              <th>阈值</th>
              <th>合并窗口</th>
              <th>通知渠道</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="rule in monitorRules" :key="rule.id" class="table-row">
              <td class="rule-name-cell">
                <span class="rule-name">{{ rule.name }}</span>
              </td>
              <td class="event-desc-cell">
                {{ rule.monitor_event }}
              </td>
              <td class="threshold-cell">
                <span v-if="rule.threshold" class="threshold">{{ rule.threshold }}</span>
                <span v-else class="no-threshold">-</span>
              </td>
              <td class="window-cell">
                <span v-if="rule.merge_window" class="window">{{ rule.merge_window }}</span>
                <span v-else class="no-window">-</span>
              </td>
              <td class="channels-cell">
                <div class="channels">
                  <span 
                    v-for="channel in getChannelsArray(rule.notification_channels)" 
                    :key="channel"
                    class="channel-tag"
                  >
                    {{ channel }}
                  </span>
                </div>
              </td>
              <td class="status-cell">
                <el-switch
                  v-model="rule.is_active"
                  @change="toggleRule(rule)"
                />
              </td>
              <td class="actions-cell">
                <el-button size="small" link @click="editRule(rule)">编辑</el-button>
                <el-button size="small" type="danger" link @click="deleteRule(rule)">删除</el-button>
              </td>
            </tr>
            <tr v-if="monitorRules.length === 0">
              <td colspan="7" class="empty-cell">暂无监控规则</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 预警事件表格 -->
    <div class="table-panel">
      <div class="panel-header">
        <h3>最新预警事件</h3>
        <el-button type="primary" size="small" @click="showAddEventDialog = true">
          新增事件
        </el-button>
      </div>
      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>企业名称</th>
              <th>事件类型</th>
              <th>风险等级</th>
              <th>事件标题</th>
              <th>发生时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="event in recentEvents" :key="event.id" class="table-row">
              <td class="company-cell">
                <span class="company-name">{{ event.company_name }}</span>
              </td>
              <td>
                <span class="event-type-tag">{{ event.event_type }}</span>
              </td>
              <td>
                <span class="risk-badge" :class="event.risk_level">
                  {{ getRiskLevelText(event.risk_level) }}
                </span>
              </td>
              <td class="event-title-cell">
                <div class="event-title">{{ event.event_title }}</div>
                <div class="event-desc" v-if="event.description">{{ event.description }}</div>
              </td>
              <td class="time-cell">
                {{ formatTime(event.occurred_at) }}
              </td>
              <td class="actions-cell">
                <el-button size="small" link @click="viewEventDetail(event)">查看</el-button>
              </td>
            </tr>
            <tr v-if="recentEvents.length === 0">
              <td colspan="6" class="empty-cell">暂无预警事件</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 新增预警事件对话框 -->
    <el-dialog v-model="showAddEventDialog" title="新增预警事件" width="500px">
      <el-form :model="newEventForm" label-width="80px">
        <el-form-item label="企业名称">
          <el-input v-model="newEventForm.company_name" placeholder="输入企业名称" />
        </el-form-item>
        <el-form-item label="事件类型">
          <el-select v-model="newEventForm.event_type" placeholder="选择事件类型">
            <el-option label="法人变更" value="法人变更" />
            <el-option label="失信" value="失信" />
            <el-option label="异常经营" value="异常经营" />
            <el-option label="负面舆情" value="负面舆情" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="风险等级">
          <el-select v-model="newEventForm.risk_level" placeholder="选择风险等级">
            <el-option label="高风险" value="high" />
            <el-option label="中风险" value="medium" />
            <el-option label="低风险" value="low" />
            <el-option label="提示信息" value="info" />
          </el-select>
        </el-form-item>
        <el-form-item label="事件标题">
          <el-input v-model="newEventForm.event_title" placeholder="输入事件标题" />
        </el-form-item>
        <el-form-item label="发生时间">
          <el-date-picker
            v-model="newEventForm.occurred_at"
            type="datetime"
            placeholder="选择发生时间"
          />
        </el-form-item>
        <el-form-item label="详细描述">
          <el-input
            v-model="newEventForm.description"
            type="textarea"
            :rows="3"
            placeholder="输入事件详细描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddEventDialog = false">取消</el-button>
        <el-button type="primary" @click="addNewEvent">确认</el-button>
      </template>
    </el-dialog>

    <!-- 新增监控规则对话框 -->
    <el-dialog v-model="showAddRuleDialog" title="新增监控规则" width="500px">
      <el-form :model="newRuleForm" label-width="100px">
        <el-form-item label="规则名称">
          <el-input v-model="newRuleForm.name" placeholder="输入规则名称" />
        </el-form-item>
        <el-form-item label="监控事件">
          <el-input v-model="newRuleForm.monitor_event" placeholder="输入监控事件描述" />
        </el-form-item>
        <el-form-item label="阈值">
          <el-input-number v-model="newRuleForm.threshold" :min="1" />
        </el-form-item>
        <el-form-item label="合并窗口">
          <el-input v-model="newRuleForm.merge_window" placeholder="如：60分钟" />
        </el-form-item>
        <el-form-item label="通知渠道">
          <el-checkbox-group v-model="newRuleForm.notification_channels">
            <el-checkbox label="站内">站内</el-checkbox>
            <el-checkbox label="邮件">邮件</el-checkbox>
            <el-checkbox label="短信">短信</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="newRuleForm.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddRuleDialog = false">取消</el-button>
        <el-button type="primary" @click="addNewRule">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '../store/index.js'
import { 
  getRiskDashboard, 
  createRiskEvent, 
  createMonitorRule, 
  updateMonitorRule, 
  deleteMonitorRule 
} from '../api/index.js'

const store = useAppStore()

// 响应式数据
const dashboardData = ref({})
const showAddEventDialog = ref(false)
const showAddRuleDialog = ref(false)
const newEventForm = ref({
  company_name: '',
  event_type: '',
  risk_level: '',
  event_title: '',
  occurred_at: new Date(),
  description: '',
  trace_id: store.traceId
})
const newRuleForm = ref({
  name: '',
  monitor_event: '',
  threshold: null,
  merge_window: '',
  notification_channels: ['站内'],
  is_active: true,
  trace_id: store.traceId
})

// 计算属性
const stats = computed(() => dashboardData.value.stats || {})
const recentEvents = computed(() => dashboardData.value.recent_events || [])
const monitorRules = computed(() => dashboardData.value.rules || [])

// 方法
const loadDashboardData = async () => {
  try {
    const data = await getRiskDashboard()
    dashboardData.value = data
  } catch (error) {
    ElMessage.error('加载数据失败')
    console.error('Failed to load dashboard data:', error)
  }
}

const getRiskLevelText = (level) => {
  const levelMap = {
    high: '高风险',
    medium: '中风险', 
    low: '低风险',
    info: '提示信息'
  }
  return levelMap[level] || level
}

const getChannelsArray = (channels) => {
  if (typeof channels === 'string') {
    return channels.split(',').filter(ch => ch.trim())
  }
  return channels || []
}

const formatTime = (timeStr) => {
  return new Date(timeStr).toLocaleString('zh-CN')
}

const viewEventDetail = (event) => {
  ElMessageBox.alert(
    `<div>
      <p><strong>企业名称：</strong>${event.company_name}</p>
      <p><strong>事件类型：</strong>${event.event_type}</p>
      <p><strong>风险等级：</strong>${getRiskLevelText(event.risk_level)}</p>
      <p><strong>事件标题：</strong>${event.event_title}</p>
      <p><strong>发生时间：</strong>${formatTime(event.occurred_at)}</p>
      <p><strong>详细描述：</strong>${event.description || '无'}</p>
    </div>`,
    '事件详情',
    {
      dangerouslyUseHTMLString: true,
      confirmButtonText: '关闭'
    }
  )
}

const addNewEvent = async () => {
  try {
    await createRiskEvent(newEventForm.value)
    ElMessage.success('预警事件添加成功')
    showAddEventDialog.value = false
    resetEventForm()
    await loadDashboardData()
  } catch (_error) {
    ElMessage.error('添加预警事件失败')
  }
}

const addNewRule = async () => {
  try {
    const payload = {
      ...newRuleForm.value,
      notification_channels: newRuleForm.value.notification_channels.join(',')
    }
    await createMonitorRule(payload)
    ElMessage.success('监控规则添加成功')
    showAddRuleDialog.value = false
    resetRuleForm()
    await loadDashboardData()
  } catch (_error) {
    ElMessage.error('添加监控规则失败')
  }
}

const toggleRule = async (rule) => {
  try {
    const payload = {
      ...rule,
      notification_channels: typeof rule.notification_channels === 'string' 
        ? rule.notification_channels 
        : rule.notification_channels.join(',')
    }
    await updateMonitorRule(rule.id, payload)
    ElMessage.success('规则状态更新成功')
  } catch (_error) {
    ElMessage.error('更新规则状态失败')
    // 回退状态
    rule.is_active = !rule.is_active
  }
}

const editRule = (_rule) => {
  // 实现编辑规则逻辑
  ElMessage.info('编辑功能开发中...')
}

const deleteRule = async (rule) => {
  try {
    await ElMessageBox.confirm(`确定要删除规则"${rule.name}"吗？`, '确认删除')
    await deleteMonitorRule(rule.id, store.traceId)
    ElMessage.success('规则删除成功')
    await loadDashboardData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除规则失败')
    }
  }
}

const resetEventForm = () => {
  newEventForm.value = {
    company_name: '',
    event_type: '',
    risk_level: '',
    event_title: '',
    occurred_at: new Date(),
    description: '',
    trace_id: store.traceId
  }
}

const resetRuleForm = () => {
  newRuleForm.value = {
    name: '',
    monitor_event: '',
    threshold: null,
    merge_window: '',
    notification_channels: ['站内'],
    is_active: true,
    trace_id: store.traceId
  }
}

// 生命周期
onMounted(() => {
  loadDashboardData()
})
</script>

<style scoped>
.risk-monitor {
  padding: 20px;
  background: #fff;
  min-height: 100%;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #1a237e;
}

.subtitle {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.stats-overview {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 32px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
  border-radius: 8px;
  color: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.stat-card.high-risk { background: #ff4d4f; }
.stat-card.medium-risk { background: #fa8c16; }
.stat-card.low-risk { background: #faad14; }
.stat-card.info { background: #1890ff; }

.stat-icon {
  font-size: 24px;
  margin-right: 12px;
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

.table-panel {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 24px;
  overflow: hidden;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  background: #fafafa;
}

.panel-header h3 {
  margin: 0;
  color: #1a237e;
  font-size: 16px;
  font-weight: 600;
}

.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 16px;
}

.data-table th {
  background: #f8f9fa;
  color: #1a237e;
  font-weight: 600;
  text-align: left;
  padding: 16px;
  border-bottom: 2px solid #e8e8e8;
  white-space: nowrap;
  vertical-align: middle; /* 确保表头垂直居中 */
}

.data-table td {
  padding: 16px;
  border-bottom: 1px solid #f0f0f0;
  vertical-align: middle; /* 确保单元格内容垂直居中 */
  text-align: left; /* 确保单元格内容水平左对齐 */
}

.data-table tbody tr:last-child td {
  border-bottom: none;
}

/* 表格行悬停效果 */
.table-row:hover {
  background-color: #f8f9fa;
}

/* 风险等级标签样式 */
.risk-badge {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  color: white;
  display: inline-block; /* 确保标签在单元格内正确对齐 */
}

.risk-badge.high { background: #ff4d4f; }
.risk-badge.medium { background: #fa8c16; }
.risk-badge.low { background: #faad14; }
.risk-badge.info { background: #1890ff; }

/* 事件类型标签 */
.event-type-tag {
  background: #e6f7ff;
  color: #1890ff;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  border: 1px solid #91d5ff;
  display: inline-block; /* 确保标签在单元格内正确对齐 */
}

/* 企业名称样式 */
.company-cell {
  min-width: 150px;
}

.company-name {
  font-weight: 500;
  color: #1a237e;
}

/* 事件标题样式 */
.event-title-cell {
  min-width: 200px;
  max-width: 300px;
}

.event-title {
  font-weight: 500;
  margin-bottom: 4px;
  color: #333;
}

.event-desc {
  font-size: 12px;
  color: #666;
  line-height: 1.4;
}

/* 时间样式 */
.time-cell {
  white-space: nowrap;
  color: #666;
  font-size: 13px;
}

/* 空数据样式 */
.empty-cell {
  text-align: center;
  color: #999;
  padding: 40px !important;
  font-style: italic;
}

/* 规则名称样式 */
.rule-name-cell {
  min-width: 120px;
}

.rule-name {
  font-weight: 500;
  color: #1a237e;
}

/* 事件描述样式 */
.event-desc-cell {
  min-width: 200px;
  max-width: 250px;
}

/* 阈值样式 */
.threshold-cell, .window-cell {
  text-align: left; /* 改为左对齐 */
}

.threshold, .window {
  background: #f0f0f0;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  color: #666;
  display: inline-block; /* 确保在单元格内正确对齐 */
}

.no-threshold, .no-window {
  color: #999;
  font-style: italic;
}

/* 通知渠道样式 */
.channels-cell {
  min-width: 150px;
}

.channels {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.channel-tag {
  background: #e6f7ff;
  color: #1890ff;
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 11px;
  border: 1px solid #91d5ff;
  display: inline-block; /* 确保标签在单元格内正确对齐 */
}

/* 状态单元格 */
.status-cell {
  text-align: left; /* 改为左对齐 */
}

/* 操作单元格 */
.actions-cell {
  white-space: nowrap;
  text-align: left; /* 改为左对齐 */
}

.actions-cell .el-button {
  margin: 0 2px;
}

/* 确保所有单元格内的内容都垂直居中 */
.company-cell,
.event-title-cell,
.time-cell,
.rule-name-cell,
.event-desc-cell,
.threshold-cell,
.window-cell,
.channels-cell,
.status-cell,
.actions-cell {
  display: table-cell;
  vertical-align: middle;
}

/* 确保表格中的内联元素也垂直居中 */
.data-table td > * {
  vertical-align: middle;
}

/* 响应式调整 */
@media (max-width: 1200px) {
  .stats-overview {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .stats-overview {
    grid-template-columns: 1fr;
  }
  
  .panel-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
}

/* 风险监控页面特定样式补充 */
.risk-monitor {
  background: #f5f5f5;
  min-height: calc(100vh - 80px);
}

.stat-card {
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.event-item, .rule-item {
  transition: all 0.2s ease;
  cursor: pointer;
}

.event-item:hover, .rule-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  transform: translateY(-1px);
}

.panel-header {
  border-bottom: 1px solid #e8e8e8;
  padding-bottom: 12px;
}
</style>