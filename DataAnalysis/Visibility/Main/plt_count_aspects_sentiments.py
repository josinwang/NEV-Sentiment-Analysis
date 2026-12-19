import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_count_aspects_sentiments.sql"
plt_dir = r"Plots/plt_count_aspects_sentiments.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# Prepare ordering and display fields
sentiment_order = ["正向", "正面", "负向", "负面", "中性"]
sentiment_colors = {
    "正向": "#2E8B57",
    "正面": "#2E8B57",
    "中性": "#D6A84F",
    "负向": "#7B4FA3",
    "负面": "#7B4FA3",
}

df_data["sentiment"] = df_data["sentiment"].astype(str)
df_data["sentiment_order"] = df_data["sentiment"].apply(
    lambda x: sentiment_order.index(x) if x in sentiment_order else len(sentiment_order)
)
df_data["aspect_total"] = df_data.groupby("aspect")["counts"].transform("sum")
df_data["counts_label"] = df_data["counts"].map(lambda x: f"{x:,}")
df_data["share"] = df_data["counts"] / df_data["aspect_total"]

aspect_order = (
    df_data[["aspect", "aspect_total"]]
    .drop_duplicates()
    .sort_values("aspect_total", ascending=False)["aspect"]
    .tolist()
)

df_data = df_data.sort_values(["aspect_total", "sentiment_order"], ascending=[False, True])

# Start plot
fig = px.bar(
    df_data,
    x="counts",
    y="aspect",
    color="sentiment",
    text="counts_label",
    orientation="h",
    category_orders={"aspect": aspect_order, "sentiment": sentiment_order},
    color_discrete_map=sentiment_colors,
    labels={"counts": "评价观点量", "aspect": "评价维度", "sentiment": "情感极性"},
    custom_data=["sentiment", "share", "aspect_total"],
)

# Beautify chart
fig.update_traces(
    marker_line_width=1.5,
    marker_line_color="#F8FBF3",
    textposition="inside",
    textfont=dict(size=12, color="white"),
    insidetextanchor="middle",
    hovertemplate=(
        "评价维度：%{y}<br>"
        "情感极性：%{customdata[0]}<br>"
        "数量：%{x:,}<br>"
        "维度内占比：%{customdata[1]:.1%}<br>"
        "维度总量：%{customdata[2]:,}<extra></extra>"
    ),
)

fig.update_layout(
    title={
        "text": "评价维度情感结构",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#1E2A1E"},
    },
    barmode="stack",
    width=1150,
    height=760,
    paper_bgcolor="#F8FBF3",
    plot_bgcolor="#F8FBF3",
    margin=dict(l=140, r=95, t=105, b=80),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#273526"),
    legend=dict(
        title="情感极性",
        orientation="h",
        yanchor="top",
        y=1.12,
        xanchor="right",
        x=1,
        font=dict(size=14),
        bgcolor="rgba(248, 251, 243, 0.88)",
    ),
    xaxis=dict(
        title="评价观点量",
        showgrid=True,
        gridcolor="#DDE8D4",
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
    text="每个评价维度的横向条形由正向 / 负向 / 中性评价观点量堆叠构成",
    xref="paper",
    yref="paper",
    x=0,
    y=1.06,
    showarrow=False,
    font=dict(size=13, color="#647660"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()