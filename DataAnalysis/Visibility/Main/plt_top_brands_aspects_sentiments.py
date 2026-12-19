import plotly.graph_objects as go
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_brands_aspects_sentiments.sql"
plt_dir = r"Plots/plt_top_brands_aspects_sentiments.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# Prepare ordering: brands and aspects are both sorted by total mentions.
df_data["brand_total"] = df_data.groupby("brand")["counts"].transform("sum")
df_data["aspect_total"] = df_data.groupby("aspect")["counts"].transform("sum")
df_data["brand_share"] = df_data["counts"] / df_data["brand_total"]

brand_order = (
    df_data[["brand", "brand_total"]]
    .drop_duplicates()
    .sort_values("brand_total", ascending=False)["brand"]
    .tolist()
)
aspect_order = (
    df_data[["aspect", "aspect_total"]]
    .drop_duplicates()
    .sort_values("aspect_total", ascending=False)["aspect"]
    .tolist()
)

counts_matrix = (
    df_data.pivot_table(index="brand", columns="aspect", values="counts", aggfunc="sum", fill_value=0)
    .reindex(index=brand_order, columns=aspect_order, fill_value=0)
)
share_matrix = counts_matrix.div(counts_matrix.sum(axis=1).replace(0, 1), axis=0)

text_matrix = [
    [f"{int(value):,}" if value > 0 else "" for value in row]
    for row in counts_matrix.values
]
custom_data = [
    [
        [
            f"{share_matrix.loc[brand, aspect]:.1%}",
            f"{int(counts_matrix.loc[brand].sum()):,}",
            f"{int(counts_matrix[aspect].sum()):,}",
        ]
        for aspect in counts_matrix.columns
    ]
    for brand in counts_matrix.index
]

# Start plot
fig = go.Figure(
    data=go.Heatmap(
        z=counts_matrix.values,
        x=counts_matrix.columns.tolist(),
        y=counts_matrix.index.tolist(),
        text=text_matrix,
        texttemplate="%{text}",
        textfont=dict(size=12, color="#1F2A1F"),
        customdata=custom_data,
        colorscale=[
            [0.00, "#FFF5F0"],
            [0.25, "#FDD9C9"],
            [0.55, "#F28E75"],
            [0.80, "#C94C4C"],
            [1.00, "#6E1F1F"],
        ],
        colorbar=dict(
            title="评价量",
            tickformat=",",
            len=0.82,
            thickness=16,
            outlinewidth=0,
        ),
        hovertemplate=(
            "品牌：%{y}<br>"
            "评价维度：%{x}<br>"
            "评价量：%{z:,}<br>"
            "品牌内占比：%{customdata[0]}<br>"
            "品牌总量：%{customdata[1]}<br>"
            "维度总量：%{customdata[2]}<extra></extra>"
        ),
        xgap=3,
        ygap=3,
    )
)

# Beautify chart
fig.update_layout(
    title={
        "text": "Top 10 汽车品牌 × 评价维度热力图",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#3A1E1A"},
    },
    width=1180,
    height=760,
    paper_bgcolor="#FFF7F3",
    plot_bgcolor="#FFF7F3",
    margin=dict(l=130, r=110, t=110, b=130),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#3A2522"),
    xaxis=dict(
        title="评价维度",
        side="bottom",
        tickangle=-35,
        showgrid=False,
        showline=False,
        ticks="",
    ),
    yaxis=dict(
        title="汽车品牌",
        autorange="reversed",
        showgrid=False,
        showline=False,
        ticks="",
    ),
)

fig.add_annotation(
    text="颜色越深表示该品牌在对应评价维度下被提及越多",
    xref="paper",
    yref="paper",
    x=0,
    y=1.07,
    showarrow=False,
    font=dict(size=13, color="#8A5A50"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()