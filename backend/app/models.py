from sqlalchemy import (
  Column, Integer, String, Enum as SQLEnum, 
  ForeignKey, DateTime, Float, Boolean, Text)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from .database import Base
import enum
from datetime import datetime,timedelta,timezone


class ExecutionStatus(enum.Enum):
    pending = 'pending'
    running = 'running'
    completed = 'completed'
    failed = 'failed'

class Upload(Base):
    __tablename__ = 'uploads'
    id = Column(Integer, primary_key=True)
    trace_id = Column(String, index=True)
    filename = Column(String)
    path = Column(String)
    size = Column(Integer)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone(timedelta(hours=8))))

class Template(Base):
    __tablename__ = 'templates'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String)

class Execution(Base):
    __tablename__ = 'executions'
    id = Column(Integer, primary_key=True)
    trace_id = Column(String, index=True)
    template_id = Column(Integer, ForeignKey('templates.id'))
    upload_id = Column(Integer, ForeignKey('uploads.id'))
    status = Column(SQLEnum(ExecutionStatus), default=ExecutionStatus.pending)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    result_path = Column(String)
    records_processed = Column(Integer)
    match_rate = Column(Float)
    risk_company_count = Column(Integer)
    duration_sec = Column(Integer)
    template = relationship('Template')
    upload = relationship('Upload')

class AuditEvent(Base):
    __tablename__ = 'audit_events'
    id = Column(Integer, primary_key=True)
    user_email = Column(String, index=True)
    trace_id = Column(String, index=True)
    path = Column(String)
    title = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone(timedelta(hours=8))))


# 信鉴·智察
# 风险监控相关模型
class RiskLevel(str, SQLEnum):
    HIGH = "high"  # 高风险
    MEDIUM = "medium"  # 中风险
    LOW = "low"  # 低风险
    INFO = "info"  # 提示信息

class MonitorRule(Base):
    __tablename__ = "monitor_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # 规则名称
    monitor_event = Column(String(200), nullable=False)  # 监控事件
    threshold = Column(Integer)  # 阈值
    merge_window = Column(String(50))  # 合并窗口
    notification_channels = Column(String(200))  # 通知渠道
    is_active = Column(Boolean, default=True)  # 状态
    created_at = Column(DateTime, default=lambda: datetime.now(timezone(timedelta(hours=8))))
    trace_id = Column(String(50), nullable=False)

class RiskEvent(Base):
    __tablename__ = "risk_events"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(200), nullable=False)  # 企业名称
    event_type = Column(String(100), nullable=False)  # 事件类型
    risk_level = Column(String(20))  # 风险等级
    event_title = Column(String(500))  # 事件标题
    occurred_at = Column(DateTime, nullable=False)  # 发生时间
    description = Column(String(5000))  # 详细描述
    trace_id = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone(timedelta(hours=8))))

class RiskStats(Base):
    __tablename__ = "risk_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    high_risk_count = Column(Integer, default=0)
    medium_risk_count = Column(Integer, default=0)
    low_risk_count = Column(Integer, default=0)
    info_count = Column(Integer, default=0)
    calculated_at = Column(DateTime, default=datetime.utcnow)
    trace_id = Column(String(50), nullable=False)


# 信鉴·报告集
class ReportType(str, enum.Enum):
    LEGAL = "法律"
    COMPARISON = "对比" 
    SUMMARY = "概要"
    DETAILED = "详尽"
    STANDARD = "标准"

class ReportStatus(str, enum.Enum):
    GENERATING = "生成中"
    COMPLETED = "已完成"
    FAILED = "生成失败"

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    # 报告基本信息
    name = Column(String(100), nullable=False)  # 如"征信报告-0b87e63d"
    company_name = Column(String(200), nullable=False)
    
    # 修复Enum列定义 - 使用String类型替代Enum
    report_type = Column(String(50), nullable=False)
    status = Column(String(50), default=ReportStatus.GENERATING.value)
    
    # 文件路径
    pdf_path = Column(String(500), nullable=True)
    html_path = Column(String(500), nullable=True)
    
    # 时间信息
    created_at = Column(DateTime, default=lambda: datetime.now(timezone(timedelta(hours=8))))
    generated_at = Column(DateTime, nullable=True)
    
    # 第三方接口相关
    third_party_request_id = Column(String(100), nullable=True)  # 第三方请求ID
    raw_data = Column(Text, nullable=True)  # 原始数据缓存
    
    def __repr__(self):
        return f"<Report {self.name} - {self.company_name}>"


# 企业搜索
SearchBase = declarative_base()

class CompanyStatus(enum.Enum):
    ACTIVE = "存续"
    CANCELLED = "注销"
    REVOKED = "吊销"

class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    credit_code = Column(String(18), unique=True, nullable=False, index=True)
    region = Column(String(100), nullable=False)
    industry = Column(String(100), nullable=False)
    registered_capital = Column(Integer, nullable=False)  # 单位：万元
    credit_score = Column(Integer, nullable=False)  # 0-1000
    status = Column(SQLEnum(CompanyStatus), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone(timedelta(hours=8))))
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "credit_code": self.credit_code,
            "region": self.region,
            "industry": self.industry,
            "registered_capital": self.registered_capital,
            "credit_score": self.credit_score,
            "status": self.status.value
        }