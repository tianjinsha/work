# app/companysearch.py
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from ..database import SessionLocal
from ..models import Company
from ..schemas import CompanySearchResponse, CreditReportResponse
from .search_mock_data import init_mock_companies
from ..deps import get_db,logger

router = APIRouter()

@router.get("/companies/search", response_model=CompanySearchResponse)
def search_companies(
    keyword: str = None,
    region: str = None,
    industry: str = None,
    min_score: int = None,
    max_score: int = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db)
):
    """
    企业搜索接口
    """
    # 初始化模拟数据
    init_mock_companies(db)
    
    # 构建查询
    query = db.query(Company)
    
    # 关键字搜索（企业名称或信用代码）
    if keyword:
        query = query.filter(
            (Company.name.contains(keyword)) | 
            (Company.credit_code.contains(keyword))
        )
    
    # 地区筛选
    if region and region != "全部地区":
        query = query.filter(Company.region == region)
    
    # 行业筛选
    if industry and industry != "全部行业":
        query = query.filter(Company.industry == industry)
    
    # 评分范围筛选
    if min_score is not None:
        query = query.filter(Company.credit_score >= min_score)
    if max_score is not None:
        query = query.filter(Company.credit_score <= max_score)
    
    # 获取总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    companies = query.offset(offset).limit(page_size).all()
    
    # 计算总页数
    total_pages = (total + page_size - 1) // page_size
    
    return CompanySearchResponse(
        companies=[company.to_dict() for company in companies],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.get("/regions")
def get_regions(db: Session = Depends(get_db)):
    """获取所有地区列表"""
    init_mock_companies(db)
    regions = db.query(Company.region).distinct().all()
    return {"regions": [region[0] for region in regions]}

@router.get("/industries")
def get_industries(db: Session = Depends(get_db)):
    """获取所有行业列表"""
    init_mock_companies(db)
    industries = db.query(Company.industry).distinct().all()
    return {"industries": [industry[0] for industry in industries]}

@router.get("/companies/{company_id}/report")
def get_credit_report(company_id: int, db: Session = Depends(get_db)):
    """获取企业信用报告（模拟第三方接口）"""
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="企业不存在")
    
    # 模拟第三方接口返回的报告信息
    # 在实际应用中，这里会调用真实的第三方征信接口
    return CreditReportResponse(
        company_id=company_id,
        report_url=f"/api/reports/{company_id}/view",
        download_url=f"/api/reports/{company_id}/download",
        generated_at=datetime.utcnow().isoformat()
    )

@router.get("/reports/{company_id}/view")
def view_credit_report(company_id: int, db: Session = Depends(get_db)):
    """在线查看信用报告（模拟）"""
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="企业不存在")
    
    # 这里应该返回PDF文件或HTML报告
    # 目前先返回模拟的JSON数据
    return {
        "company": company.to_dict(),
        "report_data": {
            "basic_info": {
                "注册地址": f"{company.region}市某区某路123号",
                "成立日期": "2018-05-15",
                "法定代表人": "张某某",
                "经营范围": f"{company.industry}相关业务"
            },
            "credit_info": {
                "信用等级": "AAA" if company.credit_score >= 900 else 
                          "AA" if company.credit_score >= 800 else
                          "A" if company.credit_score >= 700 else
                          "BBB" if company.credit_score >= 600 else
                          "BB" if company.credit_score >= 500 else
                          "B" if company.credit_score >= 400 else "C",
                "评分": company.credit_score,
                "评估日期": datetime.utcnow().strftime("%Y-%m-%d")
            },
            "risk_assessment": {
                "经营风险": "低",
                "法律风险": "低", 
                "财务风险": "中"
            }
        }
    }

@router.get("/reports/{company_id}/download")
def download_credit_report(company_id: int, db: Session = Depends(get_db)):
    """下载信用报告（模拟）"""
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="企业不存在")
    
    # 模拟生成PDF报告文件
    # 这里应该返回真实的PDF文件，现在先返回JSON
    return {
        "message": "报告下载功能",
        "company_id": company_id,
        "company_name": company.name,
        "file_url": f"/api/files/report_{company_id}.pdf",
        "file_size": "256KB"
    }