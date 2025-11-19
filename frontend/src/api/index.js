import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000' })

export function fetchTrace() { return api.get('/trace').then(r => r.data) }
export function uploadFile(traceId, file) {
  const form = new FormData()
  form.append('file', file)
  form.append('trace_id', traceId)
  return api.post('/uploads', form, { headers: { 'Content-Type': 'multipart/form-data' } }).then(r => r.data)
}
export function getTemplates() { return api.get('/templates').then(r => r.data) }
export function submitExecution(payload) { return api.post('/executions', payload).then(r => r.data) }
export function getExecution(id) { return api.get(`/executions/${id}`).then(r => r.data) }
export function downloadResult(id) { return api.get(`/executions/${id}/result`, { responseType: 'blob' }) }
export function logEvent(payload) { return api.post('/audit/events', payload).then(r => r.data) }


// 信鉴·智察
// 风险监控相关API
export function getRiskDashboard() {
  return api.get('/risk-monitor/dashboard').then(r => r.data)
}

export function getRiskStats() {
  return api.get('/risk-monitor/stats').then(r => r.data)
}

export function getMonitorRules() {
  return api.get('/risk-monitor/rules').then(r => r.data)
}

export function createMonitorRule(payload) {
  return api.post('/risk-monitor/rules', payload).then(r => r.data)
}

export function updateMonitorRule(ruleId, payload) {
  return api.put(`/risk-monitor/rules/${ruleId}`, payload).then(r => r.data)
}

export function deleteMonitorRule(ruleId, traceId) {
  return api.delete(`/risk-monitor/rules/${ruleId}`, { 
    data: { trace_id: traceId } 
  }).then(r => r.data)
}

export function getRiskEvents(skip = 0, limit = 20, riskLevel = null) {
  const params = { skip, limit }
  if (riskLevel) params.risk_level = riskLevel
  return api.get('/risk-monitor/events', { params }).then(r => r.data)
}

export function createRiskEvent(payload) {
  return api.post('/risk-monitor/events', payload).then(r => r.data)
}

export function getRiskEvent(eventId) {
  return api.get(`/risk-monitor/events/${eventId}`).then(r => r.data)
}


// 信鉴·报告集 API
export function getReports(params = {}) {
  const { skip = 0, limit = 10, company_name, report_type, status } = params;
  const queryParams = { skip, limit };
  if (company_name) queryParams.company_name = company_name;
  if (report_type) queryParams.report_type = report_type;
  if (status) queryParams.status = status;
  
  return api.get('/reports', { params: queryParams }).then(r => r.data);
}

export function createReport(payload) {
  return api.post('/reports', payload).then(r => r.data);
}

export function getReportDetail(reportId) {
  return api.get(`/reports/${reportId}`).then(r => r.data);
}

export function previewReport(reportId) {
  return api.get(`/reports/${reportId}/preview`).then(r => r.data);
}

export function downloadReport(reportId, format = 'pdf') {
  return api.get(`/reports/${reportId}/download/${format}`, { 
    responseType: 'blob' 
  }).then(r => r.data);
}

export function batchGenerateReports(payload) {
  return api.post('/reports/batch-generate', payload).then(r => r.data);
}



// 企业搜索相关API
export function searchCompanies(params) {
  return api.get('/companies/search', { params }).then(r => r.data)
}

export function getRegions() {
  return api.get('/regions').then(r => r.data)
}

export function getIndustries() {
  return api.get('/industries').then(r => r.data)
}

export function getCompanyReport(companyId) {
  return api.get(`/companies/${companyId}/report`).then(r => r.data)
}

export function downloadCompanyReport(companyId) {
  return api.get(`/reports/${companyId}/download`, { responseType: 'blob' })
}


// 主控台API
export function getDashboardOverview() {
  return api.get('/dashboard/overview').then(r => r.data)
}

export function getDashboardCharts() {
  return api.get('/dashboard/charts').then(r => r.data)
}

export function quickGenerateReport(payload) {
  return api.post('/dashboard/quick-actions/generate-report', payload).then(r => r.data)
}