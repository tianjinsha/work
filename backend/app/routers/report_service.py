import os
import json
import time
import secrets
import random
from datetime import datetime
from sqlalchemy.orm import Session
from ..models import Report, ReportStatus, ReportType
from ..deps import logger
from ..database import STORAGE_DIR


class ReportGenerator:
    def __init__(self):
        self.reports_dir = os.path.join(STORAGE_DIR, "reports")
        os.makedirs(self.reports_dir, exist_ok=True)
    
    def generate_report(self, db: Session, report_id: int, template_data: dict = None):
        """生成报告的主要逻辑"""
        report = db.get(Report, report_id)
        if not report:
            return
        
        try:
            # 1. 调用第三方征信API获取数据
            third_party_data = self._call_third_party_api(report.company_name)
            if not third_party_data:
                raise Exception("第三方API调用失败")
            
            # 2. 根据报告类型处理数据
            processed_data = self._process_report_data(third_party_data, report.report_type)
            
            # 3. 生成HTML报告
            html_content = self._generate_html_report(processed_data, report)
            html_path = os.path.join(self.reports_dir, f"{report.id}_{report.name}.html")
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # 4. 生成PDF报告
            pdf_path = self._generate_pdf_report(html_content, report)
            
            # 5. 更新报告状态
            report.status = ReportStatus.COMPLETED
            report.generated_at = datetime.utcnow()
            report.html_path = html_path
            report.pdf_path = pdf_path
            report.raw_data = json.dumps(third_party_data, ensure_ascii=False)
            
            db.commit()
            logger.info(f"报告生成完成: {report.id} - {report.name}")
            
        except Exception as e:
            logger.error(f"报告生成失败 {report.id}: {str(e)}")
            report.status = ReportStatus.FAILED
            db.commit()
    
    def _call_third_party_api(self, company_name: str) -> dict:
        """调用第三方征信API（模拟实现）"""
        # 这里应该调用真实的第三方API
        # 暂时返回模拟数据
        
        # 模拟API调用延迟
        time.sleep(2)
        
        # 模拟返回的征信数据
        return {
            "company_name": company_name,
            "credit_rating": random.choice(["AAA", "AA", "A", "BBB", "BB"]),
            "registration_info": {
                "registered_capital": f"{random.randint(100, 10000)} 万元",
                "establish_date": f"20{random.randint(10, 23)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
                "business_scope": "技术开发、技术服务等"
            },
            "financial_data": {
                "total_assets": random.randint(1000, 100000),
                "revenue": random.randint(500, 50000),
                "profit": random.randint(10, 5000)
            },
            "risk_info": {
                "legal_cases": random.randint(0, 5),
                "execution_cases": random.randint(0, 3),
                "tax_issues": random.randint(0, 2)
            }
        }
    
    def _process_report_data(self, raw_data: dict, report_type: ReportType) -> dict:
        """根据报告类型处理数据"""
        # 这里可以根据不同的报告类型返回不同的数据结构和深度
        processed = {
            "basic_info": {
                "company_name": raw_data["company_name"],
                "credit_rating": raw_data["credit_rating"]
            }
        }
        
        if report_type in [ReportType.DETAILED, ReportType.STANDARD]:
            processed["registration"] = raw_data["registration_info"]
            processed["financial"] = raw_data["financial_data"]
        
        if report_type in [ReportType.LEGAL, ReportType.DETAILED]:
            processed["risk"] = raw_data["risk_info"]
        
        return processed
    
    def _generate_html_report(self, data: dict, report: Report) -> str:
        """生成HTML格式的报告"""
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{report_name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ border-bottom: 2px solid #333; padding-bottom: 20px; }}
                .section {{ margin: 30px 0; }}
                .section-title {{ color: #2c5aa0; border-left: 4px solid #2c5aa0; padding-left: 10px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #f5f5f5; }}
                .rating-AAA {{ color: #00a000; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{report_name}</h1>
                <p>企业名称: {company_name}</p>
                <p>报告类型: {report_type}</p>
                <p>生成时间: {generate_time}</p>
            </div>
            
            <div class="section">
                <h2 class="section-title">基本信息</h2>
                <table>
                    <tr><th>企业名称</th><td>{company_name}</td></tr>
                    <tr><th>信用评级</th><td class="rating-{credit_rating}">{credit_rating}</td></tr>
                </table>
            </div>
            
            {registration_section}
            {financial_section}
            {risk_section}
            
            <div class="footer">
                <p>--- 报告结束 ---</p>
                <p>本报告由数享·信鉴集生成</p>
            </div>
        </body>
        </html>
        """
        
        # 根据报告类型动态生成不同的部分
        registration_section = ""
        if "registration" in data:
            registration_section = f"""
            <div class="section">
                <h2 class="section-title">注册信息</h2>
                <table>
                    <tr><th>注册资本</th><td>{data['registration']['registered_capital']}</td></tr>
                    <tr><th>成立日期</th><td>{data['registration']['establish_date']}</td></tr>
                    <tr><th>经营范围</th><td>{data['registration']['business_scope']}</td></tr>
                </table>
            </div>
            """
        
        financial_section = ""
        if "financial" in data:
            financial_section = f"""
            <div class="section">
                <h2 class="section-title">财务信息</h2>
                <table>
                    <tr><th>总资产</th><td>{data['financial']['total_assets']} 万元</td></tr>
                    <tr><th>营业收入</th><td>{data['financial']['revenue']} 万元</td></tr>
                    <tr><th>利润</th><td>{data['financial']['profit']} 万元</td></tr>
                </table>
            </div>
            """
        
        risk_section = ""
        if "risk" in data:
            risk_section = f"""
            <div class="section">
                <h2 class="section-title">风险信息</h2>
                <table>
                    <tr><th>法律案件</th><td>{data['risk']['legal_cases']} 件</td></tr>
                    <tr><th>被执行案件</th><td>{data['risk']['execution_cases']} 件</td></tr>
                    <tr><th>税务问题</th><td>{data['risk']['tax_issues']} 件</td></tr>
                </table>
            </div>
            """
        
        return html_template.format(
            report_name=report.name,
            company_name=data["basic_info"]["company_name"],
            report_type=report.report_type.value,
            generate_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            credit_rating=data["basic_info"]["credit_rating"],
            registration_section=registration_section,
            financial_section=financial_section,
            risk_section=risk_section
        )
    
    def _generate_pdf_report(self, html_content: str, report: Report) -> str:
        """生成PDF格式的报告"""
        # 这里应该使用PDF生成库，如weasyprint、pdfkit等
        # 暂时先保存HTML文件，在实际环境中需要实现PDF转换
        
        pdf_path = os.path.join(self.reports_dir, f"{report.id}_{report.name}.pdf")
        
        # 模拟PDF生成过程
        # 在实际环境中，这里应该调用PDF生成库
        with open(pdf_path, 'w', encoding='utf-8') as f:
            f.write("PDF版本报告 - 实际应该从HTML转换\n\n")
            f.write(f"报告名称: {report.name}\n")
            f.write(f"企业名称: {report.company_name}\n")
            f.write(f"报告类型: {report.report_type.value}\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        return pdf_path

# 创建报告生成器实例
report_generator = ReportGenerator()

def generate_report_task(db_session, report_id: int, template_data: dict):
    """后台任务：生成报告"""
    from ..database import SessionLocal
    db = SessionLocal()
    try:
        report_generator.generate_report(db, report_id, template_data)
    except Exception as e:
        logger.error(f"报告生成任务失败 {report_id}: {str(e)}")
    finally:
        db.close()

def ensure_sample_reports(db: Session):
    """确保有一些示例报告数据（用于开发测试）"""
    if db.query(Report).count() > 0:
        return
    
    sample_reports = [
        Report(
            name="征信报告-0b87e63d",
            company_name="济南华夏科技有限公司", 
            report_type=ReportType.STANDARD.value,  # 使用.value获取字符串值
            status=ReportStatus.COMPLETED.value,     # 使用.value获取字符串值
            generated_at=datetime(2025, 9, 28)
        ),
        Report(
            name="征信报告-243947dc", 
            company_name="成都恒通集团有限公司",
            report_type=ReportType.STANDARD.value,    # 使用.value获取字符串值
            status=ReportStatus.COMPLETED.value,      # 使用.value获取字符串值
            generated_at=datetime(2025, 9, 18)
        ),
    ]
    
    for report in sample_reports:
        db.add(report)
    
    db.commit()