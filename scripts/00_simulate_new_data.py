import pandas as pd
from sqlalchemy import create_engine
import os

#1. 配置MySQL连接信息
db_url = "mysql+pymysql://root:F615826915@localhost:3306/olist_business_db"
engine = create_engine(db_url)

#2. 存放CSV文件的路径
csv_folder_path = "./data/"

#3. 遍历文件夹，批量将CSV导入MySQL
for file in os.listdir(csv_folder_path):
    if file.endswith(".csv"):
        # 读取CSV文件
        file_path = os.path.join(csv_folder_path, file)

        #将文件名去掉后缀作为表名
        table_name = file.split('.')[0]
        print(f"正在读取{file}...")

        #读取CSV
        df = pd.read_csv(file_path)
        print(f"正在写入表{table_name}到MySQL...")
        #to_sql会自动建表并导入数据
        df.to_sql(name=table_name, con=engine, if_exists='replace', index=False)
        print(f"表{table_name}写入成功！\n")

print ("所有9张业务表已成功挂载到MySQL模拟业务库！")