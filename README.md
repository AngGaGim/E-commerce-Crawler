# 智能比价

## 项目简介
采集京东、淘宝、拼多多三个电商平台商品信息的服务项目

## 项目结构
```
.
├── controllers 控制器
│   ├── console
├── core 核心
├── docker 部署
├── extensions 扩展
├── fields 网络请求字段
├── migrations 数据库迁移
│   └── versions
├── models 数据库模型
├── schedule 定时任务
├── services 服务
├── tasks 异步任务
└── tests 测试
```

## 项目启动
1. 将 `.env.example` 复制为 `.env`，填写应用密钥、数据库和 Redis 密码。根据本机 Redis 地址和密码更新 `CELERY_BROKER_URL`。
2. 按需配置 `JD_COOKIE`、`TB_COOKIE`、`TB_BROWSER_COOKIES_JSON`（JSON 数组）、`MMB_COOKIE`、`MMB_SECRET`、`LLM_API_KEY` 和 `FILTER_API_KEY`。请勿提交真实凭据。独立测试脚本需要先在终端中设置对应环境变量。
3. 从项目根目录启动本地依赖
    ```bash
    docker compose --env-file .env -f docker/docker-compose.local.yaml up -d
    ```
4. 启动api服务
    ```
    flask run --debug
    ```
5. 启动定时任务（可选）
    ```
    export MODE=beat && sh docker/entrypoint.sh
    ```
   或
    ```
   celery -A app.celery beat --loglevel INFO
   ```
6. 启动异步任务（可选）
    ```
    export MODE=worker && sh docker/entrypoint.sh
    ```
    或
    ```
   celery -A app.celery worker -P gevent -c 1 --loglevel INFO   -Q goods
   ```
   
## 数据库同步
```
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```
```
flask db upgrade
```

## 数据库新增表
1. 在models中新增表或者修改表结构
2. 执行数据库同步命令生成迁移文件（写清楚迁移文件的作用）
    ```
    flask db migrate -m "add comment"
    ```
3. 执行数据库同步命令同步数据库
    ```
    flask db upgrade
    ```
   
## 存储管理
服务所需的文件或执行时生成的文件统一存储在storage路径下

文件说明：
```angular2html
├── storage 
│   ├── example  固定模板、数据
│   ├── img 
│   ├── outputs  定价数据存储
└──  ...

```