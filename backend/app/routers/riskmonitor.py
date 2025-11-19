from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from datetime import datetime

from ..database import SessionLocal
from ..models import MonitorRule, RiskEvent, RiskStats, RiskLevel, AuditEvent
from ..schemas import (
    DashboardResp, RiskStatsResp, MonitorRuleResp, 
    MonitorRuleCreate, RiskEventResp, RiskEventCreate
)
from ..deps import get_db,logger

router = APIRouter()

def ensure_risk_data(db: Session):
    """确保风险监控有初始数据"""
    # 检查是否已有监控规则
    if db.query(MonitorRule).count() == 0:
        # 添加默认监控规则
        default_rules = [
            MonitorRule(
                name="法人变更预警",
                monitor_event="企业法人信息变更",
                threshold=1,
                merge_window="60分钟",
                notification_channels="站内,邮件",
                is_active=True,
                trace_id="SYSTEM"
            ),
            MonitorRule(
                name="被执行人监控", 
                monitor_event="企业被列为被执行人",
                threshold=10,
                merge_window="1440分钟", 
                notification_channels="站内,邮件,短信",
                is_active=True,
                trace_id="SYSTEM"
            ),
            MonitorRule(
                name="负面舆情监测",
                monitor_event="企业负面舆情信息",
                threshold=3, 
                merge_window="240分钟",
                notification_channels="站内",
                is_active=True,
                trace_id="SYSTEM"
            )
        ]
        db.add_all(default_rules)
    
    # 检查是否已有预警事件
    if db.query(RiskEvent).count() == 0:
        # 添加示例预警事件
        default_events = [
            RiskEvent(
                company_name="重庆鑫源贸易有限公司",
                event_type="法人变更",
                risk_level=RiskLevel.MEDIUM,
                event_title="法人信息变更",
                occurred_at=datetime(2025, 11, 8),
                description="企业法人发生变更，需关注经营稳定性",
                trace_id="SYSTEM"
            ),
            RiskEvent(
                company_name="郑州中天集团有限公司", 
                event_type="失信",
                risk_level=RiskLevel.HIGH,
                event_title="列入失信被执行人名单",
                occurred_at=datetime(2025, 11, 2),
                description="企业因未履行法律义务被列为失信被执行人",
                trace_id="SYSTEM"
            ),
            RiskEvent(
                company_name="郑州创新科技有限公司",
                event_type="异常经营", 
                risk_level=RiskLevel.INFO,
                event_title="未按时公示年报",
                occurred_at=datetime(2025, 11, 1),
                description="企业未按时公示年度报告，存在经营异常风险",
                trace_id="SYSTEM"
            )
        ]
        db.add_all(default_events)
        db.commit()
        
        # 初始化统计
        update_risk_stats(db, "SYSTEM")

@router.get("/risk-monitor/dashboard", response_model=DashboardResp)
def get_risk_dashboard(db: Session = Depends(get_db)):
    """获取风险监控仪表盘数据"""
    # 确保有初始数据
    ensure_risk_data(db)
    
    # 获取风险统计
    risk_stats = db.query(RiskStats).order_by(desc(RiskStats.calculated_at)).first()
    
    # 获取监控规则列表
    rules = db.query(MonitorRule).filter(MonitorRule.is_active == True).all()
    
    # 获取最新的预警事件
    recent_events = db.query(RiskEvent).order_by(desc(RiskEvent.occurred_at)).limit(10).all()
    
    return {
        "stats": risk_stats,
        "rules": rules,
        "recent_events": recent_events
    }

@router.get("/risk-monitor/stats", response_model=RiskStatsResp)
def get_risk_stats(db: Session = Depends(get_db)):
    """获取风险统计数据"""
    stats = db.query(RiskStats).order_by(desc(RiskStats.calculated_at)).first()
    if not stats:
        # 返回默认统计
        return RiskStatsResp(
            high_risk_count=10,
            medium_risk_count=9,
            low_risk_count=16, 
            info_count=15,
            calculated_at=datetime.utcnow()
        )
    return stats

# 监控规则CRUD接口
@router.get("/risk-monitor/rules", response_model=List[MonitorRuleResp])
def get_monitor_rules(db: Session = Depends(get_db)):
    """获取所有监控规则"""
    rules = db.query(MonitorRule).order_by(MonitorRule.id).all()
    return rules

@router.post("/risk-monitor/rules", response_model=MonitorRuleResp)
def create_monitor_rule(rule: MonitorRuleCreate, db: Session = Depends(get_db)):
    """创建监控规则"""
    db_rule = MonitorRule(
        name=rule.name,
        monitor_event=rule.monitor_event,
        threshold=rule.threshold,
        merge_window=rule.merge_window,
        notification_channels=rule.notification_channels,
        is_active=rule.is_active,
        trace_id=rule.trace_id
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    
    # 记录审计事件
    audit_event = AuditEvent(
        user_email="system",  # 实际应该从认证信息获取
        trace_id=rule.trace_id,
        path="/risk-monitor/rules",
        title=f"创建监控规则: {rule.name}"
    )
    db.add(audit_event)
    db.commit()
    
    logger.info(f"监控规则创建成功: {db_rule.id} - {db_rule.name}")
    return db_rule

@router.put("/risk-monitor/rules/{rule_id}", response_model=MonitorRuleResp)
def update_monitor_rule(rule_id: int, rule: MonitorRuleCreate, db: Session = Depends(get_db)):
    """更新监控规则"""
    db_rule = db.get(MonitorRule, rule_id)
    if not db_rule:
        raise HTTPException(status_code=404, detail="监控规则不存在")
    
    # 更新字段
    db_rule.name = rule.name
    db_rule.monitor_event = rule.monitor_event
    db_rule.threshold = rule.threshold
    db_rule.merge_window = rule.merge_window
    db_rule.notification_channels = rule.notification_channels
    db_rule.is_active = rule.is_active
    
    db.commit()
    db.refresh(db_rule)
    
    logger.info(f"监控规则更新成功: {db_rule.id}")
    return db_rule

@router.delete("/risk-monitor/rules/{rule_id}")
def delete_monitor_rule(rule_id: int, trace_id: str, db: Session = Depends(get_db)):
    """删除监控规则"""
    db_rule = db.get(MonitorRule, rule_id)
    if not db_rule:
        raise HTTPException(status_code=404, detail="监控规则不存在")
    
    db.delete(db_rule)
    db.commit()
    
    # 记录审计事件
    audit_event = AuditEvent(
        user_email="system",
        trace_id=trace_id,
        path="/risk-monitor/rules",
        title=f"删除监控规则: {db_rule.name}"
    )
    db.add(audit_event)
    db.commit()
    
    logger.info(f"监控规则删除成功: {rule_id}")
    return {"message": "监控规则删除成功"}

# 预警事件管理接口
@router.get("/risk-monitor/events", response_model=List[RiskEventResp])
def get_risk_events(
    skip: int = 0, 
    limit: int = 20,
    risk_level: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取预警事件列表，支持分页和风险等级过滤"""
    query = db.query(RiskEvent)
    
    if risk_level:
        query = query.filter(RiskEvent.risk_level == risk_level)
    
    events = query.order_by(desc(RiskEvent.occurred_at)).offset(skip).limit(limit).all()
    return events

@router.post("/risk-monitor/events", response_model=RiskEventResp)
def create_risk_event(event: RiskEventCreate, db: Session = Depends(get_db)):
    """创建预警事件"""
    db_event = RiskEvent(
        company_name=event.company_name,
        event_type=event.event_type,
        risk_level=event.risk_level,
        event_title=event.event_title,
        occurred_at=event.occurred_at,
        description=event.description,
        trace_id=event.trace_id
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    
    # 更新风险统计
    update_risk_stats(db, event.trace_id)
    
    logger.info(f"预警事件创建成功: {db_event.id} - {db_event.company_name}")
    return db_event

@router.get("/risk-monitor/events/{event_id}", response_model=RiskEventResp)
def get_risk_event(event_id: int, db: Session = Depends(get_db)):
    """获取单个预警事件详情"""
    event = db.get(RiskEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="预警事件不存在")
    return event

# 辅助函数：更新风险统计
def update_risk_stats(db: Session, trace_id: str):
    """根据当前事件数据更新风险统计"""
    # 统计各风险级别的事件数量
    stats = db.query(
        RiskEvent.risk_level,
        func.count(RiskEvent.id).label('count')
    ).group_by(RiskEvent.risk_level).all()
    
    # 转换为字典
    stats_dict = {stat.risk_level: stat.count for stat in stats}
    
    # 创建新的统计记录
    new_stats = RiskStats(
        high_risk_count=stats_dict.get(RiskLevel.HIGH, 0),
        medium_risk_count=stats_dict.get(RiskLevel.MEDIUM, 0),
        low_risk_count=stats_dict.get(RiskLevel.LOW, 0),
        info_count=stats_dict.get(RiskLevel.INFO, 0),
        trace_id=trace_id
    )
    
    db.add(new_stats)
    db.commit()