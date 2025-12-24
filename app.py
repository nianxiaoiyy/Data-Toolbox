import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import time

# ==========================================
# 1. 页面配置 (Page Configuration)
# ==========================================
# 推理：这是进入网页的第一印象，必须放在所有 st 命令之前。
st.set_page_config(
    page_title="我的全能数据看板",
    page_icon="icon/The_cat.png",
    layout="wide",  # 使用宽屏模式，适合展示复杂图表
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
/* 全局背景图或深色背景 */
.stApp {
    background: linear-gradient(135deg, #1e1e2f 0%, #25293e 100%);
}

/* 模拟玻璃卡片样式 */
div[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    transition: transform 0.3s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border: 1px solid rgba(255, 255, 255, 0.3);
}

/* 文字颜色调整为白色系 */
h1, h2, h3, p {
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

def check_password():
    if "password_correct" not in st.session_state:
        password = st.text_input("请输入访问密码", type="password")
        if password == "123456789": # 这里设置你的密码
            st.session_state.password_correct = True
            return True
        else:
            st.warning("密码错误")
            return False
    return True

if check_password():
    # 这里放你原来的看板主程序代码
    st.title("欢迎进入全能看板")

    # ==========================================
    # 2. 数据加载层 (Data Layer) - 核心技术点
    # ==========================================
    # 推理：使用 @st.cache_data 装饰器。
    # 如果不加这个，每次你调整侧边栏的筛选器，脚本重跑，都会重新生成数据。
    # 有了这个，Streamlit 会检测函数参数没变，直接从内存拿数据，速度提升 100 倍。
    @st.cache_data
    def get_data():
        # 模拟生成 1000 条销售数据
        # 实际项目中，这里会替换成 pd.read_csv() 或 pd.read_sql()
        np.random.seed(42)
        dates = pd.date_range(start="2023-01-01", periods=1000, freq="D")
        df = pd.DataFrame({
            "日期": np.random.choice(dates, 1000),
            "城市": np.random.choice(["北京", "上海", "广州", "深圳", "成都"], 1000),
            "产品线": np.random.choice(["电子产品", "家居用品", "服装", "图书"], 1000),
            "销售额": np.random.randint(100, 5000, 1000),
            "利润": np.random.randint(10, 1000, 1000)
        })
        # 增加一个月份列，方便后续分析
        df["月份"] = df["日期"].dt.strftime("%Y-%m")
        return df

    # 加载数据
    df_original = get_data()

    # ==========================================
    # 3. 侧边栏交互层 (Interaction Layer)
    # ==========================================
    st.sidebar.header("🔍 筛选面板")

    # 城市筛选
    # multiselect 允许用户多选，默认全选
    city_filter = st.sidebar.multiselect(
        "选择城市:",
        options=df_original["城市"].unique(),
        default=df_original["城市"].unique()
    )

    # 产品筛选
    product_filter = st.sidebar.multiselect(
        "选择产品线:",
        options=df_original["产品线"].unique(),
        default=df_original["产品线"].unique()
    )

    # 关键逻辑：根据用户的交互，实时切片数据
    # 这里体现了 Pandas 的强大，一行代码完成多重逻辑筛选
    df_selection = df_original.query(
        "城市 == @city_filter & 产品线 == @product_filter"
    )

    # 异常处理：如果用户把所有选项都取消了
    if df_selection.empty:
        st.warning("⚠️ 请至少选择一个城市和产品线！")
        st.stop() # 停止运行后续代码，节省资源

    # ==========================================
    # 4. 主界面展示层 (Presentation Layer)
    # ==========================================

    st.title("🚀 交互式销售分析看板")
    st.markdown("### 数据概览")

    # --- 关键指标卡片 (KPI Metrics) ---
    # 使用 st.columns 将页面分为三列
    kpi1, kpi2, kpi3 = st.columns(3)

    total_sales = df_selection["销售额"].sum()
    total_profit = df_selection["利润"].sum()
    average_sales = df_selection["销售额"].mean()

    kpi1.metric(
        label="总销售额 (¥)",
        value=f"{total_sales:,.0f}",
        delta=f"{np.random.randint(-10, 20)}% 环比" # 模拟环比数据
    )
    kpi2.metric(
        label="总利润 (¥)",
        value=f"{total_profit:,.0f}"
    )
    kpi3.metric(
        label="平均客单价 (¥)",
        value=f"{average_sales:,.2f}"
    )

    st.divider() # 分割线

    # --- 图表区域 ---
    # 我们再次把屏幕分为左右两栏
    col1, col2 = st.columns([2, 1]) # 比例 2:1，左边宽，右边窄

    with col1:
        st.subheader("📊 销售趋势 (按月)")
        # 数据聚合：按月份汇总销售额
        sales_by_month = (
            df_selection.groupby(by=["月份"])["销售额"].sum().reset_index()
        )
        # 绘制折线图
        fig_sales = px.line(
            sales_by_month,
            x="月份",
            y="销售额",
            markers=True,
            template="plotly_white"
        )
        st.plotly_chart(fig_sales, use_container_width=True)

    with col2:
        st.subheader("🍕 利润构成 (按城市)")
        # 绘制饼图
        fig_pie = px.pie(
            df_selection,
            values="利润",
            names="城市",
            hole=0.4 # 甜甜圈图
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # ==========================================
    # 5. 明细数据层 (Data Detail)
    # ==========================================
    # 使用 expander 收起表格，保持页面整洁
    with st.expander("查看详细数据记录"):
        st.dataframe(
            df_selection,
            use_container_width=True,
            hide_index=True # 隐藏 pandas 的索引列，美观
        )
        # 提供下载按钮
        csv = df_selection.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 下载当前筛选数据为 CSV",
            data=csv,
            file_name='filtered_sales_data.csv',
            mime='text/csv',
        )
