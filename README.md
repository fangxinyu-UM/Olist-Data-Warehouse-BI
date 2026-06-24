🛒 巴西 Olist 电商全景数仓与 BI 平台 (End-to-End Data Warehouse)

📖 项目背景

本项目基于巴西最大百货电商 Olist 的真实脱敏数据集，旨在从零构建一个端到端（End-to-End）的企业级离线数据仓库。
项目涵盖了从原始 CSV 数据的抽取入库、清洗转换、数仓分层建设，到最终使用 Power BI 基于“星型模型 (Star Schema)”实现商业数据可视化的全链路开发流程。

📊 核心业务大屏展示

功能亮点：支持基于“商品品类”和“省份地域”的动态交叉过滤（Cross-Filtering），精准下钻分析每日 GMV 趋势与各州销售热度。

🛠️ 技术栈与架构

底层存储：MySQL 8.0 (模拟真实线上业务库与数仓底座)

ETL 开发：Python (Pandas, SQLAlchemy, PyMySQL)

商业智能：Power BI Desktop

架构设计：Kimball 维度建模理论 (事实表 + 维度表)

📈 数仓分层架构 (Data Warehouse Architecture)

项目严格遵循大厂标准的数据分层规范，通过 Python 脚本实现自动化流转：

ODS 层 (贴源层)：对接原始业务系统数据。

DWD 层 (明细数据层)：清洗脏数据，合并订单详情与支付数据，构建核心业务事实表。

DIM 层 (公共维度层)：构建 dim_customer 等维度表，提纯客户属性与地域全拼。

DWS / ADS 层 (汇总与应用层)：按天粒度和地域粒度沉淀业务指标。

💡 核心难点与优化 (High-Value Contributions)

1. 数据治理：彻底修复 BI 空间渲染偏移

痛点：源数据中的巴西州名采用 2 字母缩写（如 SC, SP），导致 Power BI / Bing 地图引擎严重识别偏差（如将其识别为美国南卡罗来纳州）。

解决方案：摒弃在前端 BI 工具打补丁的做法，在 ETL 脚本中引入自定义地名词典，将脏数据映射为精准的全球唯一标识（如 Santa Catarina, Brazil）。

收益：从底层解决了数据准确性问题，使着色地图 (Filled Map) 100% 精准归位至南美洲，提升了商业汇报的专业度。

2. 交互优化：解决数据粒度与时间轴断层

痛点：底层时间戳精度过高（精确到秒），导致前端折线图呈现断续的“心电图”且按数值大小错误排序。

解决方案：在 Power BI 中强制修正数据列类型，取消自作聪明的日期层次结构，还原真实的连续时间轴。

收益：还原了 2016-2018 年真实、平滑的连续业务波动曲线（完美复现黑五大促尖峰）。

3. 维度建模：构建星型模型打通全局联动

痛点：多张独立的数据表导致 BI 看板内的图表成为“孤岛”，无法实现交叉分析。

解决方案：在数据库端剥离出 dim_customer 维度表，在 Power BI 中通过外键与 dwd_order_detail 事实表建立 1对多 的星型关联。

收益：无需编写复杂 DAX 代码，实现了点击品类/地区即可全局联动的丝滑交互体验。

🚀 如何运行本项目 (How to Run)

环境准备：安装 MySQL 并创建数据库 olist_business_db。

执行 ETL 流水线：
按顺序运行 scripts/ 目录下的 Python 脚本：

python 01_build_dwd_order_detail.py
python 04_build_dim_customer.py
# ...


打开看板：使用 Power BI Desktop 打开 dashboard/Olist_Business_Dashboard.pbix，刷新数据源即可体验动态交互。

👨‍💻 作者

方鑫渝