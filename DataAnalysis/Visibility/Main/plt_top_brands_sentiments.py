import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_brands_sentiments.sql"
plt_dir = r"Plots/plt_top_brands_sentiments.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# The SQL count column may be returned as count_star() / COUNT(*) depending on engine.
df_data = df_data.rename(columns={df_data.columns[2]: "counts"})

# Prepare ordering and display fields
sentiment_order = ["正向", "正面", "负向", "负面", "中性"]
sentiment_colors = {
    "正向": "#2E8B57",
    "正面": "#2E8B57",
    "负向": "#7B4FA3",
    "负面": "#7B4FA3",
    "中性": "#D6A84F",
}

df_data["sentiment"] = df_data["sentiment"].astype(str)
df_data["sentiment_order"] = df_data["sentiment"].apply(
    lambda x: sentiment_order.index(x) if x in sentiment_order else len(sentiment_order)
)
df_data["brand_total"] = df_data.groupby("brand")["counts"].transform("sum")
df_data["counts_label"] = df_data["counts"].map(lambda x: f"{x:,}")
df_data["share"] = df_data["counts"] / df_data["brand_total"]

brand_order = (
    df_data[["brand", "brand_total"]]
    .drop_duplicates()
    .sort_values("brand_total", ascending=False)["brand"]
    .tolist()
)

df_data = df_data.sort_values(["brand_total", "sentiment_order"], ascending=[False, True])

# Start plot
fig = px.bar(
    df_data,
    x="counts",
    y="brand",
    color="sentiment",
    text="counts_label",
    orientation="h",
    category_orders={"brand": brand_order, "sentiment": sentiment_order},
    color_discrete_map=sentiment_colors,
    labels={"counts": "评价量", "brand": "汽车品牌", "sentiment": "情感极性"},
    custom_data=["sentiment", "share", "brand_total"],
)

# Beautify chart
fig.update_traces(
    marker_line_width=1.5,
    marker_line_color="#FFF8EC",
    textposition="inside",
    textfont=dict(size=12, color="white"),
    insidetextanchor="middle",
    hovertemplate=(
        "品牌：%{y}<br>"
        "情感极性：%{customdata[0]}<br>"
        "数量：%{x:,}<br>"
        "品牌内占比：%{customdata[1]:.1%}<br>"
        "品牌总量：%{customdata[2]:,}<extra></extra>"
    ),
)

fig.update_layout(
    title={
        "text": "Top 10 汽车品牌情感结构",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#241F1A"},
    },
    barmode="stack",
    width=1150,
    height=740,
    paper_bgcolor="#FFF8EC",
    plot_bgcolor="#FFF8EC",
    margin=dict(l=130, r=95, t=100, b=80),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#2A2118"),
    legend=dict(
        title="情感极性",
        orientation="h",
        yanchor="top",
        y=1.12,
        xanchor="right",
        x=1,
        font=dict(size=14),
        bgcolor="rgba(255, 248, 236, 0.85)",
    ),
    xaxis=dict(
        title="评价量",
        showgrid=True,
        gridcolor="#EBDDCB",
        zeroline=False,
        showline=False,
        tickformat=",",
    ),
    yaxis=dict(
        title="",
        showgrid=False,
        showline=False,
        ticks="",
    ),
    bargap=0.24,
    uniformtext_minsize=10,
    uniformtext_mode="hide",
)

fig.add_annotation(
    text="每个品牌的横向条形由正向 / 负向 / 中性评价量堆叠构成",
    xref="paper",
    yref="paper",
    x=0,
    y=1.06,
    showarrow=False,
    font=dict(size=13, color="#7A6A58"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()