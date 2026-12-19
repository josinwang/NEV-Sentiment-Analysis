import plotly.express as px
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_brands.sql"
plt_dir = r"Plots/plt_top_brands.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()
# Sort to ascending for horizontal bars
df_data = df_data.sort_values(by=["counts"], ascending=True)

# Prepare label text
df_data["counts_label"] = df_data["counts"].map(lambda x: f"{x:,}")

# Start plot
fig = px.bar(
    df_data,
    x="counts",
    y="brand",
    text="counts_label",
    color="counts",
    color_continuous_scale=["#A7C7E7", "#2F6C9F", "#0B2D4D"],
    labels={"counts": "评价量", "brand": "汽车品牌"},
)

# Beautify chart
fig.update_traces(
    marker_line_width=0,
    opacity=0.95,
    textposition="outside",
    textfont=dict(size=13, color="#263238"),
    hovertemplate="品牌：%{y}<br>评价量：%{x:,}<extra></extra>",
)

fig.update_layout(
    title={
        "text": "Top 10 汽车品牌评价量",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#16202A"},
    },
    width=1100,
    height=700,
    paper_bgcolor="#F7FAFC",
    plot_bgcolor="#F7FAFC",
    margin=dict(l=120, r=90, t=90, b=70),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#263238"),
    xaxis=dict(
        title="评价量",
        showgrid=True,
        gridcolor="#DDE7F0",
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
    font=dict(size=13, color="#607D8B"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()

