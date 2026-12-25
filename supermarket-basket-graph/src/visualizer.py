"""
Graph visualization - shows item co-occurrence relationships
Node size = total frequency, edge thickness = co-occurrence frequency
"""
import matplotlib.pyplot as plt
import networkx as nx
from typing import List, Tuple
from graph import ItemGraph


def visualize_graph(graph: ItemGraph, top_n_edges: int = 50) -> None:
    """Visualize top N strongest relationships in the graph"""
    # check if graph is empty
    all_items = graph.get_all_items()
    if not all_items:
        print("Graph is empty, nothing to visualize")
        return
    
    all_edges = graph.get_all_edges()
    if not all_edges:
        print("Graph has no edges, nothing to visualize")
        return
    
    # get top edges by frequency
    sorted_edges = sorted(all_edges, key=lambda x: x[2], reverse=True)
    top_edges = sorted_edges[:top_n_edges]
    
    # build networkx graph
    G = nx.Graph()
    nodes_in_top_edges = set()
    for item1, item2, weight in top_edges:
        G.add_edge(item1, item2, weight=weight)
        nodes_in_top_edges.add(item1)
        nodes_in_top_edges.add(item2)
    
    # calculate node sizes based on total frequency
    node_sizes = {}
    for item in nodes_in_top_edges:
        neighbors = graph.get_neighbors(item)
        total_freq = sum(graph.get_edge_weight(item, neighbor) for neighbor in neighbors)
        # scale with power 0.7 to avoid extreme sizes
        node_sizes[item] = 300 + (total_freq ** 0.7) * 10
    
    # normalize edge widths
    edge_weights = [G[u][v]['weight'] for u, v in G.edges()]
    if edge_weights:
        min_weight = min(edge_weights)
        max_weight = max(edge_weights)
        if max_weight > min_weight:
            edge_widths = [0.5 + 4.5 * (w - min_weight) / (max_weight - min_weight) 
                          for w in edge_weights]
        else:
            edge_widths = [2.0] * len(edge_weights)
    else:
        edge_widths = [2.0] * len(G.edges())
    
    plt.figure(figsize=(16, 12))
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # color edges by weight - darker = stronger
    edge_colors = []
    if edge_weights:
        max_w = max(edge_weights)
        min_w = min(edge_weights)
        for w in edge_weights:
            if max_w > min_w:
                normalized = (w - min_w) / (max_w - min_w)
            else:
                normalized = 0.5
            edge_colors.append(plt.cm.Blues(0.3 + 0.7 * normalized))
    else:
        edge_colors = ['gray'] * len(G.edges())
    
    # draw edges first so nodes appear on top
    nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.6, 
                          edge_color=edge_colors, style='solid')
    
    # draw nodes
    node_size_list = [node_sizes.get(node, 500) for node in G.nodes()]
    nx.draw_networkx_nodes(G, pos, node_size=node_size_list, 
                          node_color='lightblue', alpha=0.9, 
                          edgecolors='black', linewidths=1.5)
    
    # only label larger nodes to avoid clutter
    labels = {}
    for node in G.nodes():
        if node_sizes.get(node, 0) > 400:
            labels[node] = node
    
    nx.draw_networkx_labels(G, pos, labels, font_size=8, 
                           font_weight='bold', font_family='sans-serif')
    
    plt.title(f'Item Co-occurrence Graph (Top {len(top_edges)} Strongest Connections)\n'
              f'Nodes: {len(nodes_in_top_edges)}, Edges: {len(top_edges)}',
              fontsize=14, fontweight='bold', pad=20)
    
    plt.axis('off')
    plt.tight_layout()
    # Save the figure
    plt.savefig('item_network_graph.png', dpi=300, bbox_inches='tight')
    print("Graph saved as 'item_network_graph.png'")
    plt.show()

