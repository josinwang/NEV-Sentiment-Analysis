import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_models.sql"
plt_dir = r"Plots/plt_top_models.png"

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
    y="model",
    text="counts_label",
    color="counts",
    color_continuous_scale=["#F8D8A8", "#E87D35", "#843B1B"],
    labels={"counts": "评价量", "model": "车型"},
)

# Beautify chart
fig.update_traces(
    marker_line_width=0,
    opacity=0.96,
    textposition="outside",
    textfont=dict(size=13, color="#2F2A24"),
    hovertemplate="车型：%{y}<br>评价量：%{x:,}<extra></extra>",
)

fig.update_layout(
    title={
        "text": "Top 10 车型评价量",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#211A14"},
    },
    width=1100,
    height=700,
    paper_bgcolor="#FFF9F0",
    plot_bgcolor="#FFF9F0",
    margin=dict(l=140, r=90, t=90, b=70),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#2F2A24"),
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
    coloraxis_showscale=False,
    bargap=0.28,
    uniformtext_minsize=11,
    uniformtext_mode="show",
)

# Add a subtle source note / chart hint
fig.add_annotation(
    text="颜色越深表示评价量越高",
    xref="paper",
    yref="paper",
    x=0,
    y=1.06,
    showarrow=False,
    font=dict(size=13, color="#8A6A4F"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()

