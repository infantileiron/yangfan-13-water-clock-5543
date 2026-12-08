# 滴契工坊·水钟喷嘴测项精简

为滴漏水钟的喷嘴台架保留能解释十二分钟滴漏误差的测项。

## 业务背景

滴契工坊试验组 · 5 人，为科技馆维护可拆换的滴漏水钟

检修期每只喷嘴在台架上按固定水量走一轮，技师要录入六项快测指标，再等标准 12 分钟走时试验。下一轮喷嘴验收前，组长决定哪些快测还需保留。

- 重复量杯读数与称重换算几乎记录同一件事，却占两个台架操作。
- 水温通常很稳定，逐批记录成本明显但对走时误差的解释力未核对。
- 测项由习惯删减，另一班次喷嘴走时预测变差也没有留出对照。

- 上游输入为台架记录滴速、第二人量杯复测、喷嘴沉积量、启动等待、温度与背光读数，最终附标准 12 分钟试验慢快误差。
- 下游交付为检修组使用台架采集提案调整下一测次。留出误差超出护栏时延续完整采集。

## 算法与数据口径

**近邻互信息筛选、Spearman 冗余剔除与留出对照**

仅用训练批按固定排序和随机种子估计训练特征与走时误差的近邻互信息，以绝对 Spearman 秩相关去掉冗余候选。保留最多四项，训练互信息低于 0.06 nats 的字段不进候选。对比完整与保留特征的标准化加权 7 近邻回归留出 MAE；保留集增量超过 max(完整集 MAE×10%, 0.5 秒) 时维持完整采集。分析输出为工位提案，保留正式走时验收。

种子文件名为 `滴契_喷嘴台架走时_2026-11-25.csv`。CSV 按下表顺序提供字段，最多 5,000 行。样本编号在同一数据版本内唯一。服务用规范化行内容的 SHA-256 对导入去重并保留实际计算所用的输入版本。

| 列 | 用途 | 类型 | 范围或选项 |
|---|---|---|---|
| `sample_id` | 喷嘴试次 | text | 见业务口径 |
| `split` | 样本用途 | text | `训练`、`留出` |
| `test_batch` | 台架测次 | text | 见业务口径 |
| `drips` | 称重换算滴速（滴/min） | number | 1 至 150 |
| `repeat_drips` | 量杯复测滴速（滴/min） | number | 1 至 150 |
| `deposit` | 拆洗沉积（mg） | number | 0 至 50 |
| `start_delay` | 出水启动等待（s） | number | 0 至 60 |
| `water_temp` | 台架水温（°C） | number | 5 至 45 |
| `backlight` | 背光仪器读数 | number | 0 至 1023 |
| `clock_error` | 标准 12 分钟走时误差（s） | number | -180 至 180 |

计算参数为 **重复测项秩相关阈值**，取值 0.55 至 0.99，默认 0.92。在 `POST /api/runs` 的 JSON 中使用 `parameter` 字段传入。

## 一次当班交接

1. 08:40 班长导出滴契_喷嘴台架走时_2026-11-25.csv。
2. 08:55 分析员核对 180 个训练和 48 个下一班次留出喷嘴样本。
3. 09:10 设置 0.92 重复测项阈值并提交测项筛选。
4. 09:17 核对滴速与复测差别及所保留指标的留出误差。
5. 09:27 点查温度和量杯复测的决策，读取下一轮采集提案。
6. 09:35 复核员签发提案，计时员仍按标准 12 分钟实测走时。

## 快速启动

在本项目根目录执行。复制示例环境前先检查是否已有 `.env`。示例中的连接口令供本机演示，部署时为每个项目设置独立的 JWT 密钥和数据库口令。

```sh
test -e .env || cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
curl -fsS http://127.0.0.1:19452/healthz
```

API 使用 `http://127.0.0.1:19452`，接口定义为 `/openapi.json`。数据库端口为 `127.0.0.1:17952`。Nginx 网关、FastAPI、Python worker、PostgreSQL 16 和 Redis 组成完整服务。数据库、队列缓存和 CSV 文件使用各自的命名卷。

| 演示账号 | 权限 |
|---|---|
| `analyst@demo.local` | 读取，导入 CSV，提交计算 |
| `reviewer@demo.local` | 读取，签发或暂缓交接 |
| `viewer@demo.local` | 只读，下载结果和已签发的交接单 |

演示账号共用密码 `Yangfan-demo-2026`。关闭自动初始化可设 `SEED_DEMO=false`，也可以执行上述 seed 命令手动初始化。已有数据和账号保留原有内容。

## API 流程

| 操作 | 接口 | 要点 |
|---|---|---|
| 获取 JWT | `POST /api/auth/login` | JSON 包含 `email` 和 `password`。后续请求传 `Authorization: Bearer <token>` |
| 查看数据 | `GET /api/datasets` | 返回数据版本与校验和。附加 `/{dataset_id}/csv` 下载有效 CSV 样板 |
| 导入数据 | `POST /api/datasets` | JSON 包含 `name` 与完整 CSV 字符串 `csv` |
| 创建计算 | `POST /api/runs` | JSON 包含 `dataset_id`、`label`、`parameter`，返回计算 ID |
| 取结果 | `GET /api/runs/{run_id}` | 等待 `succeeded` 或 `failed`，完成后附加 `/csv` 下载结果 |
| 查业务交接建议 | `GET /api/domain/nozzle-collection-plan/{run_id}` | 返回项目专用的工位、样本或处置摘要 |
| 签审 | `POST /api/runs/{run_id}/review` | JSON 包含 `decision`、`samples`、`note` |
| 下载交接单 | `GET /api/runs/{run_id}/handoff.csv` | 签发后可下载，包含选中样本与交接记录 |
| 查审计 | `GET /api/audit` | 最近 100 条业务变更 |

可用 Python 标准库解析登录返回的 JWT：

```sh
API=http://127.0.0.1:19452
TOKEN=$(curl -fsS "$API/api/auth/login" -H 'Content-Type: application/json' \
  -d '{"email":"analyst@demo.local","password":"Yangfan-demo-2026"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -fsS "$API/api/datasets" -H "Authorization: Bearer $TOKEN"
```

## 开发与运行

- `backend/src/business` 实现本项目的输入、算法和业务交接，主要模块为 `algorithm.py`, `demo.py`, `evaluation.py`, `handoff.py`, `observations.py`, `profile.py`, `relevance.py`, `routes.py`, `selection.py`。
- `backend/src/routes`、`controllers`、`services` 处理 HTTP、数据版本、异步执行、签审、导出和审计。
- `backend/src/models`、`schemas` 定义持久化和接口数据。角色 `analyst/reviewer/viewer`、任务状态 `queued/running/succeeded/failed`、决定 `approve/hold` 定义在 `backend/src/constants/workflow.py`，被路由、worker、请求模型和数据模型使用。
- `backend/migrations/bootstrap.py` 初始化数据库表。修改代码后可执行 `docker compose up -d --build --wait` 重新装载。
- 本地开发可以先用 Compose 单独启动 `db` 和 `redis`，再在 `backend` 中按 `requirements.txt` 安装 Python 3.11 依赖。通过 `DATABASE_URL`、`REDIS_URL`、`JWT_SECRET`、`JWT_ISSUER` 和可写的 `ARTIFACTS_DIR` 配置进程，运行 `uvicorn src.main:app --port 8000` 与 `python -m src.worker`。开发机的 Redis 可使用本地实例或为容器配置临时回环端口。
- `docker compose down` 停止本项目服务并保留数据卷。需要清空模拟数据时手动执行 `docker compose down -v --remove-orphans`。
- 业务示例均为模拟数据。模型输出供交接与现场复核。项目授权沿用工作区及交付方约定。

[验收记录](../../test-artifacts/yangfan-13-water-clock/TESTING.md)
