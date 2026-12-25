<h1 align="center">🛒 E-commerce Crawler</h1>

<p align="center">
  <strong>淘宝 · 京东 ｜ 以图搜货与商品比价</strong><br>
  <sub>从一张商品清单出发，找到相似商品，再核对品牌、店铺和 SKU 价格。</sub>
</p>

<p align="center">
  <img alt="Python 3.11" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Flask 3.0" src="https://img.shields.io/badge/Flask-3.0-263238?logo=flask&logoColor=white">
  <img alt="Celery 5.3" src="https://img.shields.io/badge/Celery-5.3-37814A?logo=celery&logoColor=white">
  <img alt="PostgreSQL 15" src="https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white">
  <img alt="Redis 6" src="https://img.shields.io/badge/Redis-6-CC342D?logo=redis&logoColor=white">
</p>

<p align="center">
  <a href="#workflow">采集流程</a> ·
  <a href="#setup">本地开发</a> ·
  <a href="#import">导入商品</a> ·
  <a href="#tasks">任务与接口</a> ·
  <a href="#map">源码导航</a>
</p>

<a id="workflow"></a>
## 🔎 从主图到 SKU 价格

假设你的供货清单里有一款背包。服务会下载背包主图，分别在淘宝和京东以图搜索，保存候选商品的标题、店铺、列表价和链接。筛选后，再进入详情页核对不同规格的价格。

```mermaid
flowchart LR
    A["Excel 商品清单"] --> B["主图搜索"]
    B --> C["淘宝 · 天猫"]
    B --> D["京东"]
    C --> E["价格与品牌筛选"]
    D --> F["店铺与品牌筛选"]
    E --> G["SKU 详情"]
    F --> G
    G --> H[(PostgreSQL)]
    classDef tb fill:#fff2e5,stroke:#ea771a,color:#803900
    classDef jd fill:#fff0f0,stroke:#dc4141,color:#8c2020
    classDef db fill:#eaf2ff,stroke:#4679bf,color:#173e75
    class C tb
    class D jd
    class H db
```

| 平台 | 如何筛选候选商品 | 详情采集范围 |
| --- | --- | --- |
| 🟠 **淘宝 / 天猫** | 剔除列表价低于供货价 50% 的商品，再判断品牌 | 已匹配、待采集的官方店商品，按列表价升序处理 |
| 🔴 **京东** | 只保留官方店和平台自营店，再判断品牌 | 目前限定测试 SKU `6870209` |
| ⚪ **拼多多** | 已预留平台枚举和数据表 | 暂未接入采集任务 |

**看结果时要区分三种价格。** 列表价是搜索页展示的最低价，零售价和到手价来自详情页的具体 SKU。比价前请核对规格，尤其是容量、件数和套装。品牌模型返回 `Unknown` 时，当前规则也会保留候选商品，建议人工复核。

<a id="setup"></a>
## 🛠️ 本地开发

> [!IMPORTANT]
> 本文对应 GitHub 的 `main` 分支。Flask 启动时会因缺少 `TBGoodsNotFoundError` 定义而中断。首次运行请先看第 2 步末尾的启动检查。已有数据库请先备份，历史迁移包含删表操作。

### 1. 安装依赖

建议使用 Python 3.11、Docker Compose 和 Chrome 或 Chromium。浏览器采集默认打开可见窗口。以下命令适用于 macOS 和 Linux。

```bash
git clone https://github.com/AngGaGim/E-commerce-Crawler.git
cd E-commerce-Crawler
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

### 2. 配置服务

参照 [`.env.example`](.env.example) 填写项目根目录的 `.env`。本地 Compose 只启动 PostgreSQL 和 Redis，应用和 Worker 在宿主机运行。

| 用途 | 环境变量 | 配置说明 |
| --- | --- | --- |
| 应用密钥 | `SECRET_KEY` | 使用独立随机值 |
| PostgreSQL | `DB_USERNAME`、`DB_PASSWORD`、`DB_DATABASE` | 本地默认 `postgres` 用户、`moonlit` 库，端口 `12432` |
| Redis / Celery | `REDIS_PASSWORD`、`CELERY_BROKER_URL` | 两处密码需一致，例如 `redis://:PASSWORD@localhost:12379/1`，将 `PASSWORD` 替换为实际密码 |
| 浏览器登录 | `TB_COOKIE`、`JD_COOKIE` | 对应平台的授权会话 |
| 淘宝详情 | `TB_BROWSER_COOKIES_JSON` | 浏览器 Cookie 对象组成的 JSON 数组 |
| 品牌判断 | `FILTER_API_KEY` | [筛选服务](services/filter_service.py) 会将品牌和候选标题提交给外部模型 |

```bash
docker compose --env-file .env -f docker/docker-compose.local.yaml up -d
docker compose --env-file .env -f docker/docker-compose.local.yaml ps
```

<details>
<summary><strong>🔧 启动检查 · 异常类、数据库迁移与路由</strong></summary>

[淘宝详情服务](services/goods/tb_crawl_detail_service.py) 和 [采集服务](services/craw_service.py) 都会导入 `TBGoodsNotFoundError`。如果 [异常模块](core/errors/crawl.py) 仍缺少该类，可在本地参照同文件中的其他异常补充定义。

```python
class TBGoodsNotFoundError(BaseHTTPException):
    error_code = "tb_goods_not_found"
    description = "淘宝商品不存在或已下架"
    code = 404
```

先确认 Flask 可以加载路由，再为本地数据库启用 UUID 扩展。

```bash
python -m flask --app app routes
docker compose --env-file .env -f docker/docker-compose.local.yaml exec ai-comparator-db \
  psql -U postgres -d moonlit -c 'CREATE EXTENSION IF NOT EXISTS "uuid-ossp";'
```

[迁移 07ae05070f5b](migrations/versions/07ae05070f5b_modify_datasets_field_below_supply_price.py) 会删除 `celery_tasksetmeta` 和 `celery_taskmeta`。空库中可能还没有这两张表，需先核对迁移脚本，处理缺表问题后再运行 `python -m flask --app app db upgrade`。

</details>

### 3. 启动 API 和任务进程

完成启动检查和数据库初始化后，分别在两个已激活虚拟环境的终端中运行。

```bash
# 终端一 · Flask API
python -m flask --app app run --host 127.0.0.1 --port 3008
```

```bash
# 终端二 · Celery Worker
celery -A app.celery worker --loglevel=INFO --pool=solo \
  -Q list_crawl,filter_datasets,detail_crawl
```

<a id="import"></a>
## 📥 导入商品

将商品放在 Excel 的**当前活动工作表**，从 **第 4 行** 开始填。程序按列位置读取，以商品条码和名称的组合去重。条码建议设为文本，避免丢失开头的零。

| 列 | A | C | G | J | L | N | P | S |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 字段 | 商品名称 | 品牌 | 类目 | 条码 | 属性 | 供货价 | 零售价 | 主图链接 |
| 必填 | ✓ | ✓ | — | ✓ | — | ✓ | ✓ | ✓ |

```bash
curl -F 'file=@goods.xlsx' -F 'platforms=tb,jd' \
  http://127.0.0.1:3008/v1/input
```

导入成功后，新商品的目标平台状态为 `waiting`，后续采集需要单独触发。请保留 `platforms=tb,jd`，京东列表任务只处理淘宝列表状态已为 `finished` 的商品。

<a id="tasks"></a>
## ⚙️ 任务与接口

### 按顺序执行采集

在项目根目录执行下列命令。每条命令只负责投递任务，**等 Worker 日志确认上一步完成后再执行下一步**。任务按数据库中的状态选取商品，可能处理之前导入的记录。

```bash
# 1. 淘宝列表
celery -A app.celery call tasks.goods.tb_task.tb_crawl_task --queue list_crawl

# 2. 京东列表
celery -A app.celery call tasks.goods.jd_task.jd_crawl_task --queue list_crawl

# 3. 两个平台的品牌与店铺筛选
celery -A app.celery call schedule.check_goods_tasks.check_filter_datasets_tasks --queue filter_datasets
```

筛选结束后，可投递淘宝详情任务。请先在 [采集服务](services/craw_service.py) 中导入 `TBCrawlDetailByBrowserApiService`，当前分支遗漏了这项导入。

```bash
celery -A app.celery call tasks.goods.tb_task.tb_detail_crawl_task --queue detail_crawl
```

### HTTP 接口速查

| 方法 | 路径 | 当前行为 |
| --- | --- | --- |
| `POST` | `/v1/input` | 读取表单中的 `file` 和 `platforms`，同步导入商品 |
| `POST` | `/v1/jd_crawl` | 在当前请求中执行京东列表采集，耗时可能较长 |
| `POST` | `/v1/crawl` | 仅异步提交京东候选筛选任务 |
| `POST` | `/v1/jd_detail_crawl` | 执行限定测试 SKU 的京东详情采集 |
| `GET` | `/v1/output` | 尝试生成 Excel 并返回服务器文件路径，当前导出尚未打通 |

<details>
<summary><strong>📊 如何查看结果？为什么导出还不可用？</strong></summary>

可先在 PostgreSQL 查询候选商品。例如，以下 SQL 按主商品和列表价排列两平台的候选结果，便于核对原始供货价和匹配状态。

```sql
WITH candidates AS (
    SELECT 'tb' AS platform, main_goods_id, title, shop_name, lowest_price, is_match
    FROM tb_datasets
    UNION ALL
    SELECT 'jd', main_goods_id, title, shop_name, lowest_price, is_match
    FROM jd_datasets
)
SELECT g.sku_id, g.name, g.supply_price, c.platform, c.title,
       c.shop_name, c.lowest_price, c.is_match
FROM goods AS g
JOIN candidates AS c ON c.main_goods_id = g.id
ORDER BY g.sku_id, c.lowest_price
LIMIT 50;
```

[导出服务](services/excel/excel_service.py) 读取 `storage/example/template.xlsx` 和“淘宝查询表”，仓库提供的 [模板](storage/example/template.xlsm) 则包含“淘宝列表商品表”。此外，`Goods.is_completed` 仍引用已停用的字段。需要同时对齐模板、工作表和模型字段。

</details>

<details>
<summary><strong>🕒 哪些任务会自动执行？</strong></summary>

[Celery Beat 配置](extensions/ext_celery.py) 中的列表与详情定时任务已注释。单独启动 Beat 后，每天会投递两平台的筛选任务。Cookie 检查的调度名与实际函数名不一致，函数体也尚未实现。商品查询、任务管理和 Cookie 写入接口仍在开发中。

</details>

<a id="map"></a>
## 🗂️ 源码导航

| 想了解什么 | 从这里开始 |
| --- | --- |
| API 入口与路由 | [Flask 应用](app.py) · [控制器](controllers/console/) |
| 商品列映射与状态 | [商品模型](models/goods/goods.py) · [平台与状态枚举](models/goods/base_goods.py) |
| 以图搜货与详情解析 | [淘宝列表](services/goods/tb_crawl_service.py) · [京东列表](services/goods/jd_crawl_service.py) · [淘宝详情](services/goods/tb_crawl_detail_service.py) · [京东详情](services/goods/jd_crawl_detail_service.py) |
| 筛选与任务调度 | [筛选规则](services/filter_service.py) · [异步任务](tasks/goods/) · [定时任务](schedule/) |
| 文件与数据库 | [Excel 服务](services/excel/excel_service.py) · [本地存储](extensions/ext_storage.py) · [数据库迁移](migrations/) |

> [!NOTE]
> 请仅使用已获授权的账号、图片和商品数据。不要提交 `.env`、登录凭据或包含采购价的业务表格。调用外部模型前，请确认允许发送相应商品信息。
