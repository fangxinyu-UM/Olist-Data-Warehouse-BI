import pandas as pd
from sqlalchemy import create_engine

print("🚀 开始执行：构建 DIM 层客户维度表...")

# 1. 连接数据库
engine = create_engine("mysql+pymysql://root:F615826915@localhost:3306/olist_business_db")

# 2. 读取原始 ODS 层客户数据
print("📥 读取原始客户数据...")
df_customers = pd.read_sql("SELECT * FROM olist_customers_dataset", con=engine)

# 3. 数据清洗：复用我们刚才的“终极修复”逻辑，把州名转换为精准的全拼
brazil_states = {
    'AC': 'Acre', 'AL': 'Alagoas', 'AP': 'Amapá', 'AM': 'Amazonas', 'BA': 'Bahia',
    'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo', 'GO': 'Goiás',
    'MA': 'Maranhão', 'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul', 'MG': 'Minas Gerais',
    'PA': 'Pará', 'PB': 'Paraíba', 'PR': 'Paraná', 'PE': 'Pernambuco', 'PI': 'Piauí',
    'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte', 'RS': 'Rio Grande do Sul',
    'RO': 'Rondônia', 'RR': 'Roraima', 'SC': 'Santa Catarina', 'SP': 'São Paulo',
    'SE': 'Sergipe', 'TO': 'Tocantins'
}

print("🔄 正在清洗地理位置数据...")
# 新增一列完美的地理位置字段
df_customers['customer_state_full'] = df_customers['customer_state'].map(brazil_states).fillna(df_customers['customer_state']) + ', Brazil'

# 4. 加载到 MySQL 的 DIM 层 (维度层)
table_name = 'dim_customer'
print(f"📤 将清洗后的维度表写入数据库：{table_name} ...")
df_customers.to_sql(name=table_name, con=engine, if_exists='replace', index=False)

print("🎉 DIM 客户维度表构建完成！现在你拥有一套完美的星型模型底座了！")