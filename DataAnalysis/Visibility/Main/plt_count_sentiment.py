import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_count_sentiments.sql"
plt_dir = r"Plots/plt_count_sentiments.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# Prepare labels and ordering
sentiment_order = ["正面", "中性", "负面"]
sentiment_colors = {
    "正面": "#2E8B57",
    "中性": "#D6A84F",
    "负面": "#C94C4C",
}

df_data["counts_label"] = df_data["counts"].map(lambda x: f"{x:,}")
df_data["sentiment"] = df_data["sentiment"].astype(str)
df_data["sentiment_order"] = df_data["sentiment"].apply(
    lambda x: sentiment_order.index(x) if x in sentiment_order else len(sentiment_order)
)
df_data = df_data.sort_values("sentiment_order")

total_count = int(df_data["counts"].sum())

# Start plot
fig = px.pie(
    df_data,
    names="sentiment",
    values="counts",
    hole=0.52,
    color="sentiment",
    color_discrete_map=sentiment_colors,
)

# Beautify chart
fig.update_traces(
    textinfo="label+percent",
    texttemplate="%{label}<br>%{percent:.1%}",
    textposition="inside",
    insidetextorientation="radial",
    marker=dict(line=dict(color="#FFF8EC", width=3)),
    hovertemplate="情感极性：%{label}<br>数量：%{value:,}<br>占比：%{percent:.1%}<extra></extra>",
)

fig.update_layout(
    title={
        "text": "情感极性分布",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#2A2118"},
    },
    width=950,
    height=720,
    paper_bgcolor="#FFF8EC",
    plot_bgcolor="#FFF8EC",
    margin=dict(l=80, r=80, t=95, b=80),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=15, color="#2A2118"),
    legend=dict(
        title="情感极性",
        orientation="h",
        yanchor="bottom",
        y=-0.08,
        xanchor="center",
        x=0.5,
        font=dict(size=14),
    ),
)

fig.add_annotation(
    text=f"总计<br>{total_count:,}",
    x=0.5,
    y=0.5,
    showarrow=False,
    font=dict(size=22, color="#2A2118"),
    align="center",
)

fig.add_annotation(
    text="环形面积表示各类情感在全部评价观点中的占比",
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