# 数据库 Schema 设计

## 表 uploads
- `id` 主键
- `trace_id` 追踪ID
- `filename` 原始文件名
- `path` 存储路径
- `size` 字节大小
- `created_at` 创建时间

## 表 templates
- `id` 主键
- `name` 名称
- `description` 描述

## 表 executions
- `id` 主键
- `trace_id` 追踪ID
- `template_id` 模板ID 引用 `templates.id`
- `upload_id` 上传ID 引用 `uploads.id`
- `status` 任务状态 枚举
- `started_at` 开始时间
- `completed_at` 完成时间
- `result_path` 结果文件路径
- `records_processed` 处理记录数
- `match_rate` 匹配命中率
- `risk_company_count` 风险企业数
- `duration_sec` 计算耗时秒
