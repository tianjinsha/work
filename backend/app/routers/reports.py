from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
import os
import secrets
from datetime import datetime
from typing import List, Optional

from ..database import SessionLocal,STORAGE_DIR
from ..models import Report, ReportStatus, ReportType, AuditEvent
from ..schemas import (
    ReportListResp, ReportItem, ReportDetailResp, 
    ReportPreviewResp, ReportGenerateRequest, ReportCreate
)
from .report_service import generate_report_task, ensure_sample_reports
from ..deps import get_db,logger

router = APIRouter()

def ensure_sample_reports(db: Session):
    """确保有一些示例报告数据（用于开发测试）"""
    if db.query(Report).count() > 0:
        return
    
    sample_reports = [
        {
            "name": "征信报告-0b87e63d",
            "company_name": "济南华夏科技有限公司", 
            "report_type": ReportType.STANDARD,
            "status": ReportStatus.COMPLETED,
            "generated_at": datetime(2025, 9, 28)
        },
        {
            "name": "征信报告-243947dc", 
            "company_name": "成都恒通集团有限公司",
            "report_type": ReportType.STANDARD,
            "status": ReportStatus.COMPLETED,
            "generated_at": datetime(2025, 9, 18)
        },
        # 添加更多示例数据...
    ]
    
    for report_data in sample_reports:
        db_report = Report(**report_data)
        db.add(db_report)
    
    db.commit()
@router.get("/reports", response_model=ReportListResp)
def get_reports(
    skip: int = 0,
    limit: int = 10,
    company_name: str = None,
    report_type: str = None,
    status: str = None,
    db: Session = Depends(get_db)
):
    """获取报告列表，支持分页和筛选"""
    # 确保有示例数据
    ensure_sample_reports(db)
    
    query = db.query(Report)
    
    # 应用筛选条件
    if company_name:
        query = query.filter(Report.company_name.contains(company_name))
    if report_type:
        query = query.filter(Report.report_type == report_type)
    if status:
        query = query.filter(Report.status == status)
    
    # 获取总数和分页数据
    total = query.count()
    reports = query.order_by(Report.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "reports": reports,
        "total": total
    }

@router.post("/reports", response_model=ReportItem)
def create_report(
    report_data: ReportCreate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """创建新的报告生成任务"""
    # 生成报告名称（如：征信报告-0b87e63d）
    report_suffix = secrets.token_hex(4)
    report_name = f"征信报告-{report_suffix}"
    
    # 创建报告记录 - 使用枚举的value属性
    db_report = Report(
        name=report_name,
        company_name=report_data.company_name,
        report_type=report_data.report_type.value,  # 使用.value
        status=ReportStatus.GENERATING.value,       # 使用.value
        created_at=datetime.utcnow()
    )
    
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    # 在后台异步执行报告生成任务
    background_tasks.add_task(generate_report_task, db, db_report.id, report_data.template_data)
    
    logger.info(f"创建报告任务: {db_report.id} - {report_data.company_name}")
    return db_report

@router.get("/reports/{report_id}", response_model=ReportDetailResp)
def get_report(report_id: int, db: Session = Depends(get_db)):
    """获取报告详情"""
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    # 构建文件访问URL
    pdf_url = f"/api/reports/{report_id}/download/pdf" if report.pdf_path else None
    html_url = f"/api/reports/{report_id}/download/html" if report.html_path else None
    
    return ReportDetailResp(
        **report.__dict__,
        pdf_url=pdf_url,
        html_url=html_url
    )

@router.get("/reports/{report_id}/preview", response_model=ReportPreviewResp)
def preview_report(report_id: int, db: Session = Depends(get_db)):
    """预览报告HTML内容"""
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    if report.status != ReportStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="报告尚未生成完成")
    
    if not report.html_path or not os.path.exists(report.html_path):
        raise HTTPException(status_code=404, detail="HTML报告文件不存在")
    
    # 读取HTML内容
    try:
        with open(report.html_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except Exception as e:
        raise HTTPException(status_code=500, detail="读取报告文件失败")
    
    return ReportPreviewResp(
        html_content=html_content,
        report_id=report_id
    )

@router.get("/reports/{report_id}/download/{format}")
def download_report(report_id: int, format: str, db: Session = Depends(get_db)):
    """下载报告文件"""
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    if report.status != ReportStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="报告尚未生成完成")
    
    filename = f"{report.name}.{format}"
    
    if format == "pdf" and report.pdf_path and os.path.exists(report.pdf_path):
        return FileResponse(
            report.pdf_path, 
            filename=filename,
            media_type='application/pdf'
        )
    elif format == "html" and report.html_path and os.path.exists(report.html_path):
        return FileResponse(
            report.html_path,
            filename=filename,
            media_type='text/html'
        )
    else:
        raise HTTPException(status_code=404, detail="请求的报告格式不存在")

@router.post("/reports/batch-generate")
def batch_generate_reports(
    payload: ReportGenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """批量生成报告"""
    reports = db.query(Report).filter(Report.id.in_(payload.report_ids)).all()
    
    for report in reports:
        if report.status == ReportStatus.GENERATING:
            background_tasks.add_task(generate_report_task, db, report.id, {})
    
    return {"message": f"已提交 {len(reports)} 个报告生成任务"}