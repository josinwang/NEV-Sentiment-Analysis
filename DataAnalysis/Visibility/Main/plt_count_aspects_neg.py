import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_count_aspects_neg.sql"
plt_dir = r"Plots/plt_count_aspects_neg.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# Prepare ranking fields
df_data = df_data[df_data["aspect"] != "其他"].copy()
df_data["neg_rate"] = df_data["neg_rate"].astype(float)
df_data["neg_rate_label"] = df_data["neg_rate"].map(lambda x: f"{x:.1%}")
df_data["neg_label"] = df_data["neg"].map(lambda x: f"{int(x):,}")
df_data["total_label"] = df_data["total"].map(lambda x: f"{int(x):,}")

# Plotly horizontal bars display the first category at the bottom, so keep ascending order.
df_data = df_data.sort_values("neg_rate", ascending=True)

# Start plot
fig = px.bar(
    df_data,
    x="neg_rate",
    y="aspect",
    text="neg_rate_label",
    color="neg_rate",
    color_continuous_scale=["#F3EAF7", "#B589CC", "#7B4FA3", "#3D235C"],
    labels={"neg_rate": "负向率", "aspect": "评价维度"},
    custom_data=["neg_label", "total_label"],
)

# Beautify chart
fig.update_traces(
    marker_line_width=0,
    opacity=0.96,
    textposition="outside",
    textfont=dict(size=13, color="#2D2235"),
    hovertemplate=(
        "评价维度：%{y}<br>"
        "负向率：%{x:.1%}<br>"
        "负向评价量：%{customdata[0]}<br>"
        "总评价量：%{customdata[1]}<extra></extra>"
    ),
)

fig.update_layout(
    title={
        "text": "评价维度负向率排行",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#2D2235"},
    },
    width=1100,
    height=720,
    paper_bgcolor="#FBF7FC",
    plot_bgcolor="#FBF7FC",
    margin=dict(l=140, r=100, t=95, b=75),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#2D2235"),
    xaxis=dict(
        title="负向率",
        showgrid=True,
        gridcolor="#E6D9EC",
        zeroline=False,
        showline=False,
        tickformat=".0%",
    ),
    yaxis=dict(
        title="",
        showgrid=False,
        showline=False,
        ticks="",
    ),
    coloraxis_showscale=False,
    bargap=0.26,
    uniformtext_minsize=11,
    uniformtext_mode="show",
)

fig.add_annotation(
    text="负向率 = 负向评价量 / 该维度全部评价量，颜色越深表示负向率越高",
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