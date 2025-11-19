# app/sandboxwizard.py
from fastapi import (
    APIRouter, UploadFile, File, Form, 
    HTTPException, Depends, BackgroundTasks
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
import os, uuid,time
from threading import Thread
from datetime import datetime
from typing import Optional
from ..database import SessionLocal,STORAGE_DIR
from ..models import (
    Base, Upload as UploadModel, Template, Execution, 
    ExecutionStatus, AuditEvent,Execution, ExecutionStatus, Upload
)
from ..schemas import (
    UploadResp, TemplatesResp, TemplateItem, 
    ExecutionCreate, ExecutionResp, AuditEventCreate, AuditEventResp
)
from ..deps import get_db,logger

router = APIRouter()


def ensure_templates(db: Session):
    """确保模板数据存在"""
    if db.query(Template).count() == 0:
        db.add_all([
            Template(id=1, name='联邦评分训练', description='多方数据联合训练信用评分模型'),
            Template(id=2, name='黑名单交叉', description='隐私保护下的黑名单匹配'),
            Template(id=3, name='敏感特征评估', description='联合计算高价值特征指标')
        ])
        db.commit()

@router.post('/uploads', response_model=UploadResp)
def upload(file: UploadFile = File(...), trace_id: str = Form(...), db: Session = Depends(get_db)):
    """文件上传接口"""
    # 检查文件格式
    if not file.filename.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail='仅支持CSV文件')
    
    # 读取文件内容并检查大小
    contents = file.file.read()
    size = len(contents)
    if size > 100 * 1024 * 1024:
        raise HTTPException(status_code=400, detail='文件大小不得超过100MB')
    
    # 创建存储目录
    folder = os.path.join(STORAGE_DIR, trace_id)
    os.makedirs(folder, exist_ok=True)
    
    # 生成唯一文件名并保存文件
    fname = uuid.uuid4().hex + '.csv'
    path = os.path.join(folder, fname)
    with open(path, 'wb') as f:
        f.write(contents)
    
    # 保存上传记录到数据库
    u = UploadModel(trace_id=trace_id, filename=file.filename, path=path, size=size)
    db.add(u)
    db.commit()
    db.refresh(u)
    
    logger.info(f'upload {u.id} {u.filename} {u.size}')
    return {'id': u.id, 'filename': u.filename, 'path': u.path, 'size': u.size}

@router.get('/templates', response_model=TemplatesResp)
def templates(db: Session = Depends(get_db)):
    """获取模板列表接口"""
    ensure_templates(db)
    items = db.query(Template).all()
    return {'templates': [TemplateItem(id=i.id, name=i.name, description=i.description).model_dump() for i in items]}


# ... existing code ...
def run_execution(execution_id: int):
    # 获取数据库会话
    db_gen = get_db()
    db = next(db_gen)
    try:
        e = db.get(Execution, execution_id)
        if not e:
            return
        e.status = ExecutionStatus.running
        e.started_at = datetime.utcnow()
        db.commit()
        db.refresh(e)
        time.sleep(3)
        upload = db.get(Upload, e.upload_id)
        result_path = upload.path.replace('.csv', '_result.csv')
        try:
            with open(upload.path, 'rb') as f, open(result_path, 'wb') as out:
                data = f.read(1024 * 64)
                out.write(data)
            e.status = ExecutionStatus.completed
            e.completed_at = datetime.utcnow()
            e.result_path = result_path
            e.records_processed = 1234
            e.match_rate = 87.5
            e.risk_company_count = 42
            e.duration_sec = int((e.completed_at - e.started_at).total_seconds())
            db.commit()
        except Exception:
            e.status = ExecutionStatus.failed
            db.commit()
    finally:
        # 确保关闭数据库连接
        try:
            next(db_gen)
        except StopIteration:
            pass

# ... existing code ...

@router.post('/executions', response_model=ExecutionResp)
def create_execution(payload: ExecutionCreate, db: Session = Depends(get_db)):
    """创建执行任务接口"""
    ensure_templates(db)
    
    # 查找对应的上传文件
    upload = db.query(UploadModel).filter(
        UploadModel.trace_id == payload.trace_id, 
        UploadModel.filename == payload.upload_filename
    ).order_by(UploadModel.id.desc()).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail='上传文件不存在')
    
    # 创建执行记录
    e = Execution(
        trace_id=payload.trace_id, 
        template_id=payload.template_id, 
        upload_id=upload.id, 
        status=ExecutionStatus.pending
    )
    db.add(e)
    db.commit()
    db.refresh(e)
    
    # 在后台线程中执行计算任务
    Thread(target=run_execution, args=(e.id,), daemon=True).start()
    
    logger.info(f'execution {e.id} created')
    return {'id': e.id, 'status': e.status.value, 'summary': None}

@router.post('/executions', response_model=ExecutionResp)
def create_execution(payload: ExecutionCreate, db: Session = Depends(get_db)):
    """创建执行任务接口"""
    ensure_templates(db)
    
    # 查找对应的上传文件
    upload = db.query(UploadModel).filter(
        UploadModel.trace_id == payload.trace_id, 
        UploadModel.filename == payload.upload_filename
    ).order_by(UploadModel.id.desc()).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail='上传文件不存在')
    
    # 创建执行记录
    e = Execution(
        trace_id=payload.trace_id, 
        template_id=payload.template_id, 
        upload_id=upload.id, 
        status=ExecutionStatus.pending
    )
    db.add(e)
    db.commit()
    db.refresh(e)
    
    # 在后台线程中执行计算任务
    Thread(target=run_execution, args=(e.id,), daemon=True).start()
    
    logger.info(f'execution {e.id} created')
    return {'id': e.id, 'status': e.status.value, 'summary': None}

@router.get('/executions/{eid}', response_model=ExecutionResp)
def get_execution(eid: int, db: Session = Depends(get_db)):
    """获取执行任务状态接口"""
    e = db.get(Execution, eid)
    if not e:
        raise HTTPException(status_code=404, detail='任务不存在')
    
    # 如果任务完成，返回结果摘要
    summary = None
    if e.status == ExecutionStatus.completed:
        summary = {
            'records_processed': e.records_processed,
            'match_rate': e.match_rate,
            'risk_company_count': e.risk_company_count,
            'duration_sec': e.duration_sec
        }
    
    return {'id': e.id, 'status': e.status.value, 'summary': summary}

@router.get('/executions/{eid}/result')
def download_result(eid: int, db: Session = Depends(get_db)):
    """下载结果文件接口"""
    e = db.get(Execution, eid)
    if not e or not e.result_path:
        raise HTTPException(status_code=404, detail='结果不存在')
    
    return FileResponse(e.result_path, filename='result.csv')


