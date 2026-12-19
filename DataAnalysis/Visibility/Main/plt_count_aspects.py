import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_count_aspects.sql"
plt_dir = r"Plots/plt_count_aspects.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()
# Sort values for horizontal bars
df_data = df_data.sort_values("counts", ascending=True)

# Prepare label text
df_data["counts_label"] = df_data["counts"].map(lambda x: f"{x:,}")

# Start plot
fig = px.bar(
    df_data,
    x="counts",
    y="aspect",
    text="counts_label",
    color="counts",
    color_continuous_scale=["#DCECC9", "#83B66B", "#315C36"],
    labels={"counts": "评价观点量", "aspect": "评价维度"},
)

# Beautify chart
fig.update_traces(
    marker_line_width=0,
    opacity=0.96,
    textposition="outside",
    textfont=dict(size=13, color="#273526"),
    hovertemplate="评价维度：%{y}<br>评价观点量：%{x:,}<extra></extra>",
)

fig.update_layout(
    title={
        "text": "评价维度分布",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#1E2A1E"},
    },
    width=1100,
    height=720,
    paper_bgcolor="#F8FBF3",
    plot_bgcolor="#F8FBF3",
    margin=dict(l=140, r=100, t=95, b=75),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#273526"),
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
    coloraxis_showscale=False,
    bargap=0.26,
    uniformtext_minsize=11,
    uniformtext_mode="show",
)

fig.add_annotation(
    text="颜色越深表示该维度被提及越多",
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