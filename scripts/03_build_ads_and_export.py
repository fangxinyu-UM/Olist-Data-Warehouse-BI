import pandas as pd
from sqlalchemy import create_engine
import os

print("🚀 开始执行 ADS 层汇总与 Tableau 数据导出任务...")

# 1. 连接数据库
engine = create_engine("mysql+pymysql://root:F615826915@localhost:3306/olist_business_db")

# 2. 读取数据 (从 DWD 拿业务事实，从 ODS 拿用户维度)
print("📥 正在读取 DWD 明细数据与客户维度数据...")
df_dwd = pd.read_sql("SELECT * FROM dwd_order_detail", con=engine)
df_customers = pd.read_sql("SELECT customer_id, customer_state FROM olist_customers_dataset", con=engine)

# 3. 数据转换与拼接
print("🔄 正在关联用户地理位置并进行区域聚合...")
df_merged = pd.merge(df_dwd, df_customers, on='customer_id', how='inner')
df_valid = df_merged[~df_merged['order_status'].isin(['canceled', 'unavailable'])]

# 按省份聚合
df_ads = df_valid.groupby('customer_state').agg(
    total_orders=('order_id', 'nunique'),
    total_gmv=('price', 'sum')
).reset_index()

# 🌟 终极修复：在 ETL 层将缩写映射为完整的州名全拼
# 避免 Bing 地图将 SC 误认为是美国南卡罗来纳州，将 PR 误认为是波多黎各
brazil_states = {
    'AC': 'Acre', 'AL': 'Alagoas', 'AP': 'Amapá', 'AM': 'Amazonas', 'BA': 'Bahia',
    'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo', 'GO': 'Goiás',
    'MA': 'Maranhão', 'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul', 'MG': 'Minas Gerais',
    'PA': 'Pará', 'PB': 'Paraíba', 'PR': 'Paraná', 'PE': 'Pernambuco', 'PI': 'Piauí',
    'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte', 'RS': 'Rio Grande do Sul',
    'RO': 'Rondônia', 'RR': 'Roraima', 'SC': 'Santa Catarina', 'SP': 'São Paulo',
    'SE': 'Sergipe', 'TO': 'Tocantins'
}

# 利用 map 函数进行全拼映射，然后再拼上 ', Brazil'
df_ads['customer_state'] = df_ads['customer_state'].map(brazil_states).fillna(df_ads['customer_state']) + ', Brazil'

df_ads['total_gmv'] = df_ads['total_gmv'].round(2)
df_ads = df_ads.sort_values(by='total_gmv', ascending=False)

# 4. 加载到 MySQL 的 ADS 层 (保留数仓底座)
table_name = 'ads_regional_sales_summary'
print(f"📤 正在将计算结果写入数据库 ADS 层...")
df_ads.to_sql(name=table_name, con=engine, if_exists='replace', index=False)

# ==========================================
# 5. Tableau/Power BI 自动化推送环节
# ==========================================
print("📦 正在生成前端报表专用的静态文件...")
# 创建一个专门存放报表数据的文件夹
export_dir = "./tableau_data_feed"
if not os.path.exists(export_dir):
    os.makedirs(export_dir)

# 导出为带 BOM 的 UTF-8 CSV (防止中文或特殊字符乱码)
export_path = f"{export_dir}/ads_regional_sales.csv"
df_ads.to_csv(export_path, index=False, encoding='utf-8-sig')

print(f"🎉 任务成功！已生成数据源文件: {export_path}")
print("👉 现在你可以直接在 BI 工具里点击刷新，查收修复后的精准地图啦！")