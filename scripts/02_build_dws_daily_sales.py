import pandas as pd
from sqlalchemy import create_engine

# 1. 连接数据库
engine = create_engine("mysql+pymysql://root:F615826915@localhost:3306/olist_business_db")

# 2. 读取 DWD 层明细数据
print("📥 正在读取 DWD 明细层数据...")
df_dwd = pd.read_sql("SELECT * FROM dwd_order_detail", con=engine)

# 3. 数据清洗与过滤
# 剔除无效订单
df_valid = df_dwd[~df_dwd['order_status'].isin(['canceled', 'unavailable'])].copy()
# 将字符串时间转换为纯日期格式 (YYYY-MM-DD)
df_valid['sale_date'] = pd.to_datetime(df_valid['order_purchase_timestamp']).dt.date

# 4. 核心聚合计算 (GroupBy)
print("🔄 正在聚合生成 DWS 层每日指标...")
df_dws = df_valid.groupby('sale_date').agg(
    total_orders=('order_id', 'nunique'),  # 独立订单数
    total_gmv=('price', 'sum'),            # 总销售额
    total_freight=('freight_value', 'sum') # 总运费
).reset_index()

# 保留两位小数
df_dws['total_gmv'] = df_dws['total_gmv'].round(2)
df_dws['total_freight'] = df_dws['total_freight'].round(2)

# 5. 加载回数据库
table_name = 'dws_daily_sales_summary'
df_dws.to_sql(name=table_name, con=engine, if_exists='replace', index=False)
print(f"🎉 任务成功！已生成 DWS 汇总表: {table_name}")