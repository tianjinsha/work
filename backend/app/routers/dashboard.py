from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, distinct
from datetime import datetime, timedelta
import secrets

from ..database import SessionLocal
from ..models import Report, RiskEvent, MonitorRule, RiskStats, AuditEvent, Company, Execution
from ..schemas import (
    DashboardOverviewResp, QuickActionRequest, QuickActionResponse,
    ReportListResp, ReportItem, RiskEventResp, AuditEventResp, RiskStatsResp,ReportStatus,
    DashboardChartsResp, ChartDataItem, DistributionItem, AuditEventCreate
)
from .report_service import generate_report_task
from ..deps import get_db,logger

router = APIRouter()

@router.post("/audit/events", response_model=AuditEventResp)
def create_audit_event(payload: AuditEventCreate, db: Session = Depends(get_db)):
    """创建审计事件"""
    ae = AuditEvent(
        user_email=payload.user_email, 
        trace_id=payload.trace_id, 
        path=payload.path, 
        title=payload.title
    )
    db.add(ae)
    db.commit()
    db.refresh(ae)
    
    logger.info(f'audit {ae.id} {ae.user_email} {ae.title}')
    return AuditEventResp.from_orm(ae)

@router.get("/dashboard/overview", response_model=DashboardOverviewResp)
def get_dashboard_overview(db: Session = Depends(get_db)):
    """获取主控台概览数据"""
    # 获取一个月前的日期
    one_month_ago = datetime.utcnow().date() - timedelta(days=30)
    
    # 最近一个月报告生成数量
    month_reports = db.query(Report).filter(
        func.date(Report.created_at) >= one_month_ago
    ).count()
    
    # 最近一个月风险事件数量
    month_risk_events = db.query(RiskEvent).filter(
        func.date(RiskEvent.created_at) >= one_month_ago
    ).count()
    
    # 活跃监控规则数量
    active_monitor_rules = db.query(MonitorRule).filter(
        MonitorRule.is_active == True
    ).count()
    
    # 企业总数
    total_companies = db.query(Company).count()
    
    # 获取最新风险统计
    risk_stats = db.query(RiskStats).order_by(desc(RiskStats.calculated_at)).first()
    if not risk_stats:
        # 如果没有风险统计，创建一个默认的
        risk_stats = RiskStats(
            high_risk_count=0,
            medium_risk_count=0, 
            low_risk_count=0,
            info_count=0,
            calculated_at=datetime.utcnow(),
            trace_id="SYSTEM"
        )
    
    # 获取最近活动（审计事件）
    recent_activities_db = db.query(AuditEvent).order_by(
        desc(AuditEvent.created_at)
    ).limit(5).all()
    
    # 将SQLAlchemy模型转换为Pydantic模型
    recent_activities = [AuditEventResp.from_orm(activity) for activity in recent_activities_db]
    
    # 同样转换risk_stats
    risk_stats_resp = RiskStatsResp.from_orm(risk_stats) if risk_stats else RiskStatsResp(
        high_risk_count=0,
        medium_risk_count=0,
        low_risk_count=0,
        info_count=0,
        calculated_at=datetime.ctsnow(),
        trace_id="SYSTEM"
    )
    
    return DashboardOverviewResp(
        today_reports=month_reports,
        today_risk_events=month_risk_events,
        active_monitor_rules=active_monitor_rules,
        total_companies=total_companies,
        risk_stats=risk_stats_resp,
        recent_activities=recent_activities
    )

@router.get("/dashboard/charts", response_model=DashboardChartsResp)
def get_dashboard_charts(db: Session = Depends(get_db)):
    """获取主控台图表数据"""
    # 企业地区分布
    report_trend_data = db.query(
        Company.region,
        func.count(Company.id).label('count')
    ).group_by(Company.region).all()
    
    report_trend = [
        DistributionItem(name=item[0] or '未知', value=item[1]) 
        for item in report_trend_data
    ]
    
    # 企业行业分布
    risk_distribution_data = db.query(
        Company.industry,
        func.count(Company.id).label('count')
    ).group_by(Company.industry).all()
    
    risk_distribution = [
        DistributionItem(name=item[0] or '未知', value=item[1]) 
        for item in risk_distribution_data
    ]
    
    # 企业信用评分分布 (这里我们模拟一些数据)
    report_type_distribution = [
        DistributionItem(name='A级', value=25),
        DistributionItem(name='B级', value=35),
        DistributionItem(name='C级', value=20),
        DistributionItem(name='D级', value=10),
        DistributionItem(name='E级', value=5),
    ]
    
    # 企业状态分布
    execution_stats_data = db.query(
        Company.status,
        func.count(Company.id).label('count')
    ).group_by(Company.status).all()
    
    execution_stats = [
        DistributionItem(name=item[0] or '未知', value=item[1]) 
        for item in execution_stats_data
    ]
    
    return DashboardChartsResp(
        report_trend=report_trend,
        risk_distribution=risk_distribution,
        report_type_distribution=report_type_distribution,
        execution_stats=execution_stats
    )

@router.post("/dashboard/quick-actions/generate-report", response_model=QuickActionResponse)
def quick_generate_report(
    request: QuickActionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """快速生成报告"""
    try:
        # 生成报告名称
        report_suffix = secrets.token_hex(4)
        report_name = f"征信报告-{report_suffix}"
        
        # 创建报告记录
        db_report = Report(
            name=report_name,
            company_name=request.company_name,
            report_type=request.report_type.value,
            status=ReportStatus.GENERATING.value,
            created_at=datetime.ctsnow()
        )
        
        db.add(db_report)
        db.commit()
        db.refresh(db_report)
        
        # 在后台异步执行报告生成任务
        background_tasks.add_task(generate_report_task, db, db_report.id, {})
        
        # 记录审计事件
        audit_event = AuditEvent(
            user_email="system",  # 实际应该从认证信息获取
            trace_id="DASHBOARD_QUICK_ACTION",
            path="/dashboard/quick-actions/generate-report",
            title=f"快速生成报告: {request.company_name} - {request.report_type.value}"
        )
        db.add(audit_event)
        db.commit()        
        logger.info(f"快速生成报告成功: {db_report.id} - {request.company_name}")
        
        return QuickActionResponse(
            success=True,
            message="报告生成任务已提交",
            report_id=db_report.id
        )
        
    except Exception as e:
        logger.error(f"快速生成报告失败: {str(e)}")
        return QuickActionResponse(
            success=False,
            message=f"报告生成失败: {str(e)}"
        )

@router.get("/dashboard/recent-reports", response_model=ReportListResp)
def get_recent_reports(db: Session = Depends(get_db)):
    """获取最近生成的报告"""
    reports_db = db.query(Report).order_by(
        desc(Report.created_at)
    ).limit(5).all()
    
    # 转换为Pydantic模型 - 修复：使用 ReportItem 而不是 ReportResp
    reports = [ReportItem.from_orm(report) for report in reports_db]
    
    return ReportListResp(
        reports=reports,
        total=len(reports)
    )

@router.get("/dashboard/recent-risk-events", response_model=list[RiskEventResp])
def get_recent_risk_events(db: Session = Depends(get_db)):
    """获取最近风险事件"""
    events_db = db.query(RiskEvent).order_by(
        desc(RiskEvent.occurred_at)
    ).limit(5).all()
    
    # 转换为Pydantic模型
    events = [RiskEventResp.from_orm(event) for event in events_db]
    
    return events