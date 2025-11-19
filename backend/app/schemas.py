from pydantic import BaseModel
from typing import Optional, List
from enum import Enum
from datetime import datetime

class TraceResp(BaseModel):
    trace_id: str

class UploadResp(BaseModel):
    id: int
    filename: str
    path: str
    size: int

class TemplateItem(BaseModel):
    id: int
    name: str
    description: str

class TemplatesResp(BaseModel):
    templates: List[TemplateItem]

class ExecutionCreate(BaseModel):
    trace_id: str
    template_id: int
    upload_filename: str

class ExecutionResp(BaseModel):
    id: int
    status: str
    summary: Optional[dict] = None

class AuditEventCreate(BaseModel):
    user_email: str
    trace_id: str
    path: str
    title: str

class AuditEventResp(BaseModel):
    id: int
    user_email: str
    trace_id: str
    path: str
    title: str
    created_at: datetime  # 添加这个字段

    class Config:
        from_attributes = True



# 信鉴·智察

# 风险监控相关模式
class MonitorRuleBase(BaseModel):
    name: str
    monitor_event: str
    threshold: Optional[int] = None
    merge_window: Optional[str] = None
    notification_channels: str
    is_active: bool = True

class MonitorRuleCreate(MonitorRuleBase):
    trace_id: str

class MonitorRuleResp(MonitorRuleBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class RiskEventBase(BaseModel):
    company_name: str
    event_type: str
    risk_level: str
    event_title: str
    occurred_at: datetime
    description: Optional[str] = None

class RiskEventCreate(RiskEventBase):
    trace_id: str

class RiskEventResp(RiskEventBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class RiskStatsResp(BaseModel):
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    info_count: int
    calculated_at: datetime
    
    class Config:
        from_attributes = True

class DashboardResp(BaseModel):
    stats: RiskStatsResp
    rules: List[MonitorRuleResp]
    recent_events: List[RiskEventResp]


# 信鉴·报告集

class ReportType(str, Enum):
    LEGAL = "法律"
    COMPARISON = "对比"
    SUMMARY = "概要" 
    DETAILED = "详尽"
    STANDARD = "标准"

class ReportStatus(str, Enum):
    GENERATING = "生成中"
    COMPLETED = "已完成"
    FAILED = "生成失败"

# 请求模式
class ReportCreate(BaseModel):
    company_name: str
    report_type: ReportType
    template_data: Optional[dict] = None  # 定制化模板数据

class ReportGenerateRequest(BaseModel):
    report_ids: List[int]

# 响应模式  
class ReportItem(BaseModel):
    id: int
    name: str
    company_name: str
    report_type: str
    status: str
    generated_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ReportListResp(BaseModel):
    reports: List[ReportItem]
    total: int

class ReportDetailResp(ReportItem):
    pdf_url: Optional[str] = None
    html_url: Optional[str] = None

class ReportPreviewResp(BaseModel):
    html_content: str
    report_id: int


# 企业搜索
# schemas.py 中添加以下内容
class CompanyStatus(str, Enum):
    ACTIVE = "存续"
    CANCELLED = "注销"
    REVOKED = "吊销"

class CompanyBase(BaseModel):
    name: str
    credit_code: str
    region: str
    industry: str
    registered_capital: int  # 单位：万元
    credit_score: int
    status: CompanyStatus

class CompanyCreate(CompanyBase):
    pass

class Company(CompanyBase):
    id: int
    
    class Config:
        from_attributes = True

class CompanySearchParams(BaseModel):
    keyword: Optional[str] = None
    region: Optional[str] = None
    industry: Optional[str] = None
    min_score: Optional[int] = None
    max_score: Optional[int] = None
    page: int = 1
    page_size: int = 10

class CompanySearchResponse(BaseModel):
    companies: List[Company]
    total: int
    page: int
    page_size: int
    total_pages: int

class CreditReportResponse(BaseModel):
    company_id: int
    report_url: str
    download_url: str
    generated_at: str


# 主控台

class DashboardOverviewResp(BaseModel):
    today_reports: int
    today_risk_events: int
    active_monitor_rules: int
    total_companies: int
    risk_stats: RiskStatsResp
    recent_activities: List[AuditEventResp]

class ChartDataItem(BaseModel):
    date: str
    count: int

class DistributionItem(BaseModel):
    name: str
    value: int

class DashboardChartsResp(BaseModel):
    report_trend: List[DistributionItem]
    risk_distribution: List[DistributionItem]
    report_type_distribution: List[DistributionItem]
    execution_stats: List[DistributionItem]

class QuickActionRequest(BaseModel):
    company_name: str
    report_type: ReportType

class QuickActionResponse(BaseModel):
    success: bool
    message: str
    report_id: Optional[int] = None