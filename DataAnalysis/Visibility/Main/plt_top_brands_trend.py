import pandas as pd
import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_brands_trend.sql"
plt_dir = r"Plots/plt_top_brands_trend.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# Prepare trend fields
df_data["week"] = pd.to_datetime(df_data["week"])
df_data["counts"] = df_data["counts"].astype(int)
df_data["brand_total"] = df_data.groupby("brand")["counts"].transform("sum")

brand_order = (
    df_data[["brand", "brand_total"]]
    .drop_duplicates()
    .sort_values("brand_total", ascending=False)["brand"]
    .tolist()
)

# Fill missing brand-week combinations with 0 to keep each line continuous.
full_index = pd.MultiIndex.from_product(
    [sorted(df_data["week"].unique()), brand_order],
    names=["week", "brand"],
)
df_plot = (
    df_data.set_index(["week", "brand"])["counts"]
    .reindex(full_index, fill_value=0)
    .reset_index()
)
df_plot = df_plot.sort_values(["brand", "week"])
df_plot["counts_smooth"] = df_plot.groupby("brand")["counts"].transform(
    lambda s: s.rolling(window=3, min_periods=1, center=True).mean()
)
df_plot["brand_total"] = df_plot.groupby("brand")["counts"].transform("sum")
df_plot["counts_label"] = df_plot["counts"].map(lambda x: f"{x:,}")
df_plot["counts_smooth_label"] = df_plot["counts_smooth"].map(lambda x: f"{x:,.0f}")
df_plot["week_label"] = df_plot["week"].dt.strftime("%Y-%m-%d")

# A 3-color palette keeps brands visually distinguishable in a dense trend chart.
brand_colors = [
    "#2E8B57", "#7B4FA3", "#D6A84F", "#C94C4C", "#2F6C9F",
    "#E87D35", "#4B8F8C", "#8A6F2A", "#B65F82", "#5C6BC0",
    "#6E7F40", "#A4472A", "#3C587A", "#A176B5", "#6B8E23",
    "#C07F4F", "#4F6F52", "#8F4A44", "#557A95", "#9A7B4F",
]
color_map = {brand: brand_colors[i % len(brand_colors)] for i, brand in enumerate(brand_order)}

# Start plot
fig = px.line(
    df_plot,
    x="week",
    y="counts_smooth",
    color="brand",
    category_orders={"brand": brand_order},
    color_discrete_map=color_map,
    line_shape="spline",
    labels={"week": "周", "counts_smooth": "平滑评价量", "brand": "汽车品牌"},
    custom_data=["brand", "week_label", "counts_smooth_label", "counts_label", "brand_total"],
)

# Beautify chart
fig.update_traces(
    line=dict(width=3),
    opacity=0.88,
    hovertemplate=(
        "品牌：%{customdata[0]}<br>"
        "周起始日期：%{customdata[1]}<br>"
        "平滑评价量：%{customdata[2]}<br>"
        "原始评价量：%{customdata[3]}<br>"
        "品牌总量：%{customdata[4]:,}<extra></extra>"
    ),
)

fig.update_layout(
    title={
        "text": "Top 3 汽车品牌时间热度趋势",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#1F2A32"},
    },
    width=1280,
    height=780,
    paper_bgcolor="#F7FAFC",
    plot_bgcolor="#F7FAFC",
    margin=dict(l=90, r=210, t=105, b=95),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#263238"),
    legend=dict(
        title="汽车品牌",
        orientation="v",
        yanchor="top",
        y=1,
        xanchor="left",
        x=1.02,
        font=dict(size=12),
        bgcolor="rgba(247, 250, 252, 0.9)",
    ),
    xaxis=dict(
        title="时间（按周）",
        showgrid=True,
        gridcolor="#DDE7F0",
        zeroline=False,
        showline=False,
        tickformat="%Y-%m-%d",
        tickangle=-35,
    ),
    yaxis=dict(
        title="平滑评价量",
        showgrid=True,
        gridcolor="#DDE7F0",
        zeroline=False,
        showline=False,
        tickformat=",",
    ),
    hovermode="x unified",
)

fig.add_annotation(
    text="曲线展示 3 周居中移动平均后的评价热度；hover 中保留当周原始评价量",
    xref="paper",
    yref="paper",
    x=0,
    y=1.06,
    showarrow=False,
    font=dict(size=13, color="#607D8B"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()