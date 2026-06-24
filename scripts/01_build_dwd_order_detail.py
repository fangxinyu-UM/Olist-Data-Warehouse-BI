import pandas as pd
from sqlalchemy import create_engine

print("🚀 开始执行 DWD 层宽表构建任务...")

# ==========================================
# 步骤 0: 连接数据库
# ==========================================
# 请确保密码是你刚才设置的密码
db_url = "mysql+pymysql://root:F615826915@localhost:3306/olist_business_db"
engine = create_engine(db_url)

# ==========================================
# 步骤 1: Extract (抽取数据)
# ==========================================
print("📥 正在从 MySQL 抽取基础表数据...")
# 用 Pandas 直接执行 SQL 语句读取整张表
df_orders = pd.read_sql("SELECT * FROM olist_orders_dataset", con=engine)
df_items = pd.read_sql("SELECT * FROM olist_order_items_dataset", con=engine)
df_products = pd.read_sql("SELECT * FROM olist_products_dataset", con=engine)

print(f"✅ 抽取完成: 订单表({len(df_orders)}行), 订单详情表({len(df_items)}行), 商品表({len(df_products)}行)")

# ==========================================
# 步骤 2: Transform (转换与合并数据)
# ==========================================
print("🔄 正在进行数据 Join (拼接) 和清洗...")

# 动作 1: 把“订单表”和“订单详情表”通过 order_id 拼起来 (Inner Join)
# 这样我们就知道每个订单里具体卖了什么商品，以及价格
df_merge_1 = pd.merge(df_orders, df_items, on='order_id', how='inner')

# 动作 2: 继续把上一步的结果和“商品表”通过 product_id 拼起来 (Left Join)
# 这样我们就把商品的类别名称也拉取过来了
df_wide = pd.merge(df_merge_1, df_products, on='product_id', how='left')

# 动作 3: 提取我们真正关心的核心列 (降维，去掉不需要的冗余字段)
columns_to_keep = [
    'order_id',                  # 订单号
    'customer_id',               # 客户ID
    'order_status',              # 订单状态
    'order_purchase_timestamp',  # 下单时间
    'product_id',                # 商品ID
    'price',                     # 商品价格
    'freight_value',             # 运费
    'product_category_name'      # 商品类别
]
df_final_wide = df_wide[columns_to_keep]

print(f"✅ 转换完成: 生成 DWD 层宽表，共 {len(df_final_wide)} 行，{len(df_final_wide.columns)} 列")

# ==========================================
# 步骤 3: Load (加载回数据仓库)
# ==========================================
print("📤 正在将宽表写入数据库的 DWD 层...")
table_name = 'dwd_order_detail'

# 将结果 DataFrame 存回 MySQL，命名为 dwd_order_detail
df_final_wide.to_sql(name=table_name, con=engine, if_exists='replace', index=False)

print(f"🎉 任务成功！已生成宽表: {table_name}")