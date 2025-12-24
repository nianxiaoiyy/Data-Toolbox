import pandas as pd
import streamlit as st
import os


@st.cache_data  # 缓存推理：如果不加，每次在看板点个按钮，都会重新读一次硬盘，文件大时会卡死
def load_local_data(file_path):
    """
    一个健壮的数据加载函数，包含异常处理和自动格式化。
    """
    # 1. 检查路径是否存在
    if not os.path.exists(file_path):
        st.error(f"找不到文件: {file_path}")
        return None

    try:
        # 2. 根据后缀名自动选择读取方式
        if file_path.endswith('.csv'):
            # 推理：CSV 容易出现中文乱码，这里通过 encoding 参数解决
            # 'gbk' 或 'utf-8-sig' 是处理 Excel 导出的 CSV 的常用编码
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        elif file_path.endswith(('.xlsx', '.xls')):
            # 推理：Excel 可能有多个 Sheet，默认读第一个
            df = pd.read_excel(file_path)
        else:
            st.error("不支持的文件格式！请使用 CSV 或 Excel。")
            return None

        # 3. 数据清洗（核心逻辑）
        # 将列名中的空格去掉，防止后续筛选出错
        df.columns = [str(c).strip() for c in df.columns]

        # 尝试自动将包含“日期”字样的列转为日期对象
        for col in df.columns:
            if "日期" in col or "date" in col.lower():
                df[col] = pd.to_datetime(df[col], errors='coerce')

        return df

    except Exception as e:
        st.error(f"数据加载出错: {e}")
        return None


# 在主程序中使用
DATA_PATH = "data/train.csv"  # 建议在项目目录下建立 data 文件夹
df = load_local_data(DATA_PATH)

if df is not None:
    st.success("✅ 数据导入成功！")
    st.write(df.head())  # 先看前 5 行确认没问题