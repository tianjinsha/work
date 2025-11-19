import random
from datetime import datetime
from sqlalchemy.orm import Session
from ..models import Company, CompanyStatus

# 模拟数据配置
REGIONS = ["北京", "上海", "广州", "深圳", "杭州", "南京", "武汉", "成都", "西安", "长沙", "青岛", "大连"]
INDUSTRIES = ["科技", "金融", "制造", "房地产", "医疗", "教育", "餐饮", "零售", "物流", "农业"]
COMPANY_NAMES = ["华夏", "中天", "金诚", "盛世", "卓越", "创新", "世纪", "环球", "国际", "东方"]
COMPANY_TYPES = ["集团", "实业", "科技", "投资", "发展", "控股", "股份", "有限公司"]

def generate_credit_code():
    """生成模拟的统一社会信用代码"""
    return f"91{random.randint(10000000000000, 99999999999999):014d}"

def generate_company_name():
    """生成模拟的企业名称"""
    city = random.choice(["兰州", "济南", "成都", "长沙", "武汉", "北京", "上海", "广州"])
    name = random.choice(COMPANY_NAMES)
    company_type = random.choice(COMPANY_TYPES)
    return f"{city}{name}{company_type}"

def generate_credit_score():
    """生成信用评分，偏向于中等分数"""
    return random.choices(
        range(300, 1000),
        weights=[1] * 200 + [2] * 300 + [3] * 200,
        k=1
    )[0]

def get_score_grade(score):
    """根据分数返回等级"""
    if score >= 900:
        return "AAA"
    elif score >= 800:
        return "AA"
    elif score >= 700:
        return "A"
    elif score >= 600:
        return "BBB"
    elif score >= 500:
        return "BB"
    elif score >= 400:
        return "B"
    else:
        return "C"

def init_mock_companies(db: Session, count=50):
    """初始化模拟公司数据"""
    if db.query(Company).count() >= count:
        return
    
    companies = []
    for i in range(count):
        credit_score = generate_credit_score()
        company = Company(
            name=generate_company_name(),
            credit_code=generate_credit_code(),
            region=random.choice(REGIONS),
            industry=random.choice(INDUSTRIES),
            registered_capital=random.randint(1000, 50000),
            credit_score=credit_score,
            status=random.choice(list(CompanyStatus))
        )
        companies.append(company)
    
    db.add_all(companies)
    db.commit()
    print(f"已生成 {len(companies)} 条模拟企业数据")