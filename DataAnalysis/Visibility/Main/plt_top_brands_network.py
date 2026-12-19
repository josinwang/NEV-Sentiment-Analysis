import math
from pathlib import Path

import networkx as nx
import plotly.graph_objects as go

import CarComments.DataBase.Python.imp_db_def as ibd

# Default parameter
sql_dir = r"SQL/sql_select_top_brands_network.sql"
plt_dir = r"Plots/plt_top_brands_network.png"

# Prepare path
cur_dir = Path(__file__).resolve().parent
plt_path = cur_dir / plt_dir
sql_path = cur_dir / sql_dir
sql_data = sql_path.read_text(encoding="utf-8-sig")

# Start DB connection
db_connect = ibd.connect_db()
# Get data to DF object
df_data = db_connect.execute(sql_data).df()

# Prepare network data
df_data["weight"] = df_data["weight"].astype(int)
df_data = df_data.sort_values("weight", ascending=False).reset_index(drop=True)

# Build weighted undirected graph
graph = nx.Graph()
for _, row in df_data.iterrows():
    graph.add_edge(row["brand1"], row["brand2"], weight=int(row["weight"]))

node_strength = {
    node: sum(edge_data["weight"] for _, _, edge_data in graph.edges(node, data=True))
    for node in graph.nodes
}
node_degree = dict(graph.degree())

max_strength = max(node_strength.values()) if node_strength else 1
min_weight = int(df_data["weight"].min()) if len(df_data) else 0
max_weight = int(df_data["weight"].max()) if len(df_data) else 1
edge_count = len(df_data)
node_count = len(graph.nodes)

# Use one global layout after lowering the SQL threshold. A larger k value increases
# node repulsion, and the normalized coordinates make the network fill the canvas.
components = sorted(nx.connected_components(graph), key=len, reverse=True)
node_component = {
    node: component_idx
    for component_idx, component_nodes in enumerate(components, start=1)
    for node in component_nodes
}

layout_k = 4.2 / math.sqrt(max(node_count, 1))
pos = nx.spring_layout(
    graph,
    seed=12,
    weight=None,
    k=layout_k,
    iterations=1500,
    scale=1,
)

xs = [coord[0] for coord in pos.values()]
ys = [coord[1] for coord in pos.values()]
min_x, max_x = min(xs), max(xs)
min_y, max_y = min(ys), max(ys)
x_span = max(max_x - min_x, 1e-9)
y_span = max(max_y - min_y, 1e-9)

pos = {
    node: (
        ((x - min_x) / x_span - 0.5) * 10,
        ((y - min_y) / y_span - 0.5) * 7,
    )
    for node, (x, y) in pos.items()
}

# Draw edges individually so each edge can have its own width and hover text.
edge_traces = []
for brand1, brand2, edge_data in graph.edges(data=True):
    weight = edge_data["weight"]
    x0, y0 = pos[brand1]
    x1, y1 = pos[brand2]
    width = 0.8 + 4.2 * (weight - min_weight) / max(max_weight - min_weight, 1)
    opacity = 0.14 + 0.38 * (weight - min_weight) / max(max_weight - min_weight, 1)

    edge_traces.append(
        go.Scatter(
            x=[x0, x1],
            y=[y0, y1],
            mode="lines",
            line=dict(width=width, color=f"rgba(126, 68, 88, {opacity:.3f})"),
            hoverinfo="text",
            text=f"品牌组合：{brand1} - {brand2}<br>共现次数：{weight:,}",
            showlegend=False,
        )
    )

node_x = []
node_y = []
node_text = []
node_hover = []
node_size = []
node_color = []

for node in graph.nodes:
    x, y = pos[node]
    strength = node_strength[node]
    node_x.append(x)
    node_y.append(y)
    node_text.append(node)
    node_size.append(22 + 38 * math.sqrt(strength / max_strength))
    node_color.append(strength)
    node_hover.append(
        f"品牌：{node}<br>"
        f"所属集群：{node_component[node]}<br>"
        f"连接品牌数：{node_degree[node]:,}<br>"
        f"共现强度：{strength:,}"
    )

node_trace = go.Scatter(
    x=node_x,
    y=node_y,
    mode="markers+text",
    text=node_text,
    textposition="top center",
    textfont=dict(size=13, color="#2E1D24"),
    hoverinfo="text",
    hovertext=node_hover,
    marker=dict(
        size=node_size,
        color=node_color,
        colorscale=[
            [0.00, "#FDECEF"],
            [0.35, "#F3A6A6"],
            [0.70, "#C94C4C"],
            [1.00, "#6E1F3A"],
        ],
        showscale=True,
        colorbar=dict(
            title="共现强度",
            tickformat=",",
            len=0.75,
            thickness=16,
            outlinewidth=0,
        ),
        line=dict(width=2, color="#FFF7F3"),
        opacity=0.96,
    ),
    showlegend=False,
)

# Start plot
fig = go.Figure(data=edge_traces + [node_trace])

# Beautify chart
fig.update_layout(
    title={
        "text": "汽车品牌 TOP-N 共现网络关系图",
        "x": 0.02,
        "xanchor": "left",
        "font": {"size": 24, "color": "#2E1D24"},
    },
    width=1320,
    height=900,
    paper_bgcolor="#FFF7F3",
    plot_bgcolor="#FFF7F3",
    margin=dict(l=50, r=100, t=115, b=75),
    font=dict(family="Microsoft YaHei, SimHei, Arial", size=14, color="#2E1D24"),
    hovermode="closest",
    xaxis=dict(
        range=[-5.8, 5.8],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        visible=False,
    ),
    yaxis=dict(
        range=[-4.2, 4.2],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        visible=False,
    ),
)

fig.add_annotation(
    text=(
        f"节点大小表示品牌共现强度，连线越粗表示共现越频繁；布局已按全局网络展开以减少节点挤压。"
        f"当前展示 {node_count} 个品牌、{edge_count} 条关系、{len(components)} 个集群"
    ),
    xref="paper",
    yref="paper",
    x=0,
    y=1.06,
    showarrow=False,
    font=dict(size=13, color="#8A5A66"),
    align="left",
)

# Save picture
fig.write_image(plt_path, scale=2)
fig.show()