import matplotlib.pyplot as plt
import networkx as nx

G = nx.DiGraph()

edges = [
    ("123", "213", {"color": "tab:red"}),
    ("123", "231", {"color": "tab:blue"}),
    ("213", "132", {"color": "tab:blue"}),
    ("213", "123", {"color": "tab:red"}),
    ("231", "312", {"color": "tab:blue"}),
    ("231", "321", {"color": "tab:red"}),
    ("132", "312", {"color": "tab:red"}),
    ("132", "321", {"color": "tab:blue"}),
    ("312", "123", {"color": "tab:blue"}),
    ("312", "132", {"color": "tab:red"}),
    ("321", "231", {"color": "tab:red"}),
    ("321", "213", {"color": "tab:blue"})
]
G.add_edges_from(edges)

edge_colors = [G[u][v]["color"] for u, v in G.edges()]

pos = nx.spring_layout(G, k=0.5, iterations=50, seed=42)

plt.figure(figsize=(8, 6))
nx.draw(
    G,
    pos=pos,
    with_labels=True,
    arrows=True,
    arrowsize=10,
    node_color="skyblue",
    node_size=1000,
    edgecolors="black",
    #edge_color="gray",
    font_size=10,
    font_weight="bold",
    edge_color=edge_colors,
    connectionstyle="arc3,rad=0.1"
)

plt.title("Spring Layout Network Graph")
plt.show()
