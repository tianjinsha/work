from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, SessionLocal
from app.models import Base,AuditEvent
from app.schemas import TraceResp,AuditEventResp,AuditEventCreate
from app.routers.sandboxwizard import router as sandboxwizard_router
from app.routers.riskmonitor import router as riskmonitor_router
from app.routers.reports import router as reports_router
from app.routers.companysearch import router as companysearch_router
from app.routers.dashboard import router as dashboard_router
from app.routers.sandboxwizard import ensure_templates
from app.routers.riskmonitor import ensure_risk_data
from app.routers.reports import ensure_sample_reports
from app.routers.search_mock_data import init_mock_companies
import uuid
from sqlalchemy.orm import Session
from app.deps import get_db,logger

# 创建FastAPI应用实例
app = FastAPI(title='数享·信鉴集 API')

# 添加CORS中间件，允许所有来源的跨域请求
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

# 注册路由模块
app.include_router(sandboxwizard_router, tags=["隐私计算沙箱"])
app.include_router(riskmonitor_router, tags=["风险监控"])
app.include_router(reports_router, tags=["报告管理"])
app.include_router(companysearch_router, tags=["企业搜索"])
app.include_router(dashboard_router, tags=["主控台"])

# 创建数据库表
Base.metadata.create_all(bind=engine)
# 生成追踪ID接口
@app.get('/trace', response_model=TraceResp)
def get_trace():
    tid = 'TRACE-' + uuid.uuid4().hex[:8].upper()
    logger.info(f'trace {tid}')
    return {'trace_id': tid}

# 请求日志中间件
@app.middleware('http')
async def log_requests(request: Request, call_next):
    logger.info(f'{request.method} {request.url.path}')
    try:
        response = await call_next(request)
        logger.info(f'{response.status_code} {request.url.path}')
        return response
    except Exception as e:
        logger.error(str(e))
        raise e
# 创建审计事件接口
@app.post('/audit/events', response_model=AuditEventResp)
def create_audit_event(payload: AuditEventCreate, db: Session = Depends(get_db)):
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
    
    # 使用 from_orm 来确保所有字段都被正确序列化
    return AuditEventResp.from_orm(ae)
# 在 main.py 的启动部分确保表被创建
@app.on_event("startup")
def startup_event():
    # 确保所有表都被创建

    # 添加示例数据
    db = SessionLocal()
    try:
        ensure_templates(db)
        ensure_risk_data(db)
        ensure_sample_reports(db)
        init_mock_companies(db)
        db.commit()
    finally:
        db.close()