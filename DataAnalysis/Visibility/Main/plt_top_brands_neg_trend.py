import pandas as pd
import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_brands_neg_trend.sql"
plt_dir = r"Plots/plt_top_brands_neg_trend.png"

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
df_data["neg_cnt"] = df_data["neg_cnt"].astype(int)
df_data["neg_rate"] = df_data["neg_rate"].astype(float)
df_data["brand_total"] = df_data.groupby("brand")["counts"].transform("sum")

brand_order = (
    df_data[["brand", "brand_total"]]
    .drop_duplicates()
    .sort_values("brand_total", ascending=False)["brand"]
    .tolist()
)

# Fill missing brand-week combinations so the three lines share the same time axis.
full_index = pd.MultiIndex.from_product(
    [sorted(df_data["week"].unique()), brand_order],
    names=["week", "brand"],
)
df_plot = (
    df_data.set_index(["week", "brand"])[["counts", "neg_cnt", "neg_rate"]]
    .reindex(full_index)
    .reset_index()
)
df_plot[["counts", "neg_cnt"]] = df_plot[["counts", "neg_cnt"]].fillna(0).astype(int)
df_plot["neg_rate"] = df_plot["neg_rate"].fillna(0).astype(float)
df_plot["brand_total"] = df_plot.groupby("brand")["counts"].transform("sum")
df_plot = df_plot.sort_values(["brand", "week"])
df_plot["neg_rate_smooth"] = df_plot.groupby("brand")["neg_rate"].transform(
    lambda s: s.rolling(window=3, min_periods=1, center=True).mean()
)
df_plot["week_label"] = df_plot["week"].dt.strftime("%Y-%m-%d")
df_plot["neg_rate_label"] = df_plot["neg_rate"].map(lambda x: f"{x:.1%}")
df_plot["neg_rate_smooth_label"] = df_plot["neg_rate_smooth"].map(lambda x: f"{x:.1%}")
df_plot["counts_label"] = df_plot["counts"].map(lambda x: f"{x:,}")
df_plot["neg_cnt_label"] = df_plot["neg_cnt"].map(lambda x: f"{x:,}")

brand_colors = ["#2E8B57", "#7B4FA3", "#D6A84F"]
color_map = {brand: brand_colors[i % len(brand_colors)] for i, brand in enumerate(brand_order)}

# Start plot
fig = px.line(
    df_plot,
    x="week",
    y="neg_rate_smooth",
    color="brand",
    markers=False,
    line_shape="spline",
    category_orders={"brand": brand_order},
    color_discrete_map=color_map,
    labels={"week": "周", "neg_rate_smooth": "平滑负向率", "brand": "汽车品牌"},
    custom_data=["brand", "week_label", "neg_rate_smooth_label", "neg_rate_label", "neg_cnt_label", "counts_label", "brand_total"],
)

# Beautify chart
fig.update_traces(
    line=dict(width=4),
    opacity=0.95,
    hovertemplate=(
        "品牌：%{customdata[0]}<br>"
        "周起始日期：%{customdata[1]}<br>"
        "平滑负向率：%{customdata[2]}<br>"
        "原始负向率：%{customdata[3]}<br>"
        "负向评价量：%{customdata[4]}<br>"
        "总评价量：%{customdata[5]}<br>"
        "品牌总量：%{customdata[6]:,}<extra></extra>"
    ),
)

fig.update_layout(
    title={
        "text": "Top 3 汽车品牌负向率趋势",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#2D2235"},
    },
    width=1180,
    height=720,
    paper_bgcolor="#FBF7FC",
    plot_bgcolor="#FBF7FC",
    margin=dict(l=90, r=160, t=105, b=95),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#2D2235"),
    legend=dict(
        title="汽车品牌",
        orientation="v",
        yanchor="top",
        y=1,
        xanchor="left",
        x=1.02,
        font=dict(size=13),
        bgcolor="rgba(251, 247, 252, 0.9)",
    ),
    xaxis=dict(
        title="时间（按周）",
        showgrid=True,
        gridcolor="#E6D9EC",
        zeroline=False,
        showline=False,
        tickformat="%Y-%m-%d",
        tickangle=-35,
    ),
    yaxis=dict(
        title="平滑负向率",
        showgrid=True,
        gridcolor="#E6D9EC",
        zeroline=False,
        showline=False,
        tickformat=".0%",
        rangemode="tozero",
    ),
    hovermode="x unified",
)

fig.add_annotation(
    text="曲线展示 3 周居中移动平均后的负向率；hover 中保留当周原始负向率",
    xref="paper",
    yref="paper",
    x=0,
    y=1.06,
    showarrow=False,
    font=dict(size=13, color="#7A647F"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()