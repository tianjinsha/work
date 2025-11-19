# 数享·信鉴集 API 文档
# =======================

## 追踪ID
- `GET /trace` 返回 `trace_id`

## 文件上传
- `POST /uploads` form-data: `file`(CSV), `trace_id`
- 约束：CSV，<=100MB
- 响应：`{id, filename, path, size}`

## 模板
- `GET /templates` 返回三种模板列表

## 提交执行
- `POST /executions` body: `{trace_id, template_id, upload_filename}`
- 响应：`{id, status, summary}`

## 执行状态
- `GET /executions/{id}` 返回任务状态与摘要

## 结果下载
- `GET /executions/{id}/result` 返回结果文件
