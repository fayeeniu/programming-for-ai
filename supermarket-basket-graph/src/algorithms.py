"""
Graph algorithms for supermarket item analysis
Includes BFS, merge sort, top-k pairs, and recommendation algorithms
"""
from collections import deque
from typing import Dict, List, Tuple
from graph import ItemGraph


def bfs_related_items(graph: ItemGraph, start_item: str, max_depth: int) -> Dict[str, int]:
    """BFS to find related items within max_depth"""
    # early return for empty graph or invalid item
    if not graph.get_all_items() or start_item not in graph.get_all_items():
        return {}
    
    if max_depth < 0:
        return {}
    
    result = {start_item: 0}
    if max_depth == 0:
        return result
    
    # standard BFS setup
    queue = deque([(start_item, 0)])
    visited = {start_item}  # avoid cycles
    
    while queue:
        current_item, current_depth = queue.popleft()
        
        if current_depth >= max_depth:
            continue
        
        neighbors = graph.get_neighbors(current_item)
        for neighbor in neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                next_depth = current_depth + 1
                result[neighbor] = next_depth
                
                if next_depth < max_depth:
                    queue.append((neighbor, next_depth))
    
    return result


def merge_sort_pairs(pairs: List[Tuple[str, str, int]]) -> List[Tuple[str, str, int]]:
    """Merge sort for pairs, sorted by frequency (descending)"""
    if len(pairs) <= 1:
        return pairs
    
    # split, sort, merge
    mid = len(pairs) // 2
    left_sorted = merge_sort_pairs(pairs[:mid])
    right_sorted = merge_sort_pairs(pairs[mid:])
    
    return _merge_pairs(left_sorted, right_sorted)


def _merge_pairs(left: List[Tuple[str, str, int]], right: List[Tuple[str, str, int]]) -> List[Tuple[str, str, int]]:
    """Merge two sorted lists of pairs"""
    result = []
    i, j = 0, 0
    
    # merge in descending order by frequency (index 2)
    while i < len(left) and j < len(right):
        if left[i][2] >= right[j][2]:  # higher frequency first
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    
    # append leftovers
    while i < len(left):
        result.append(left[i])
        i += 1
    
    while j < len(right):
        result.append(right[j])
        j += 1
    
    return result


def get_top_k_pairs(graph: ItemGraph, k: int) -> List[Tuple[str, str, int]]:
    """Get top k most frequent pairs"""
    if not graph.get_all_items() or k <= 0:
        return []
    
    all_edges = graph.get_all_edges()
    if not all_edges:
        return []
    
    # sort and take first k
    sorted_edges = merge_sort_pairs(all_edges)
    return sorted_edges[:k]


def _get_frequency(pair: Tuple[str, int]) -> int:
    """Helper to get frequency from (item, freq) tuple"""
    return pair[1]


def recommend_items(graph: ItemGraph, item: str, top_n: int) -> List[Tuple[str, int]]:
    """Recommend items based on co-occurrence frequency"""
    if item not in graph.get_all_items() or top_n <= 0:
        return []
    
    neighbors = graph.get_neighbors(item)
    if not neighbors:
        return []
    
    # collect neighbors with their frequencies
    neighbor_frequencies = []
    for neighbor in neighbors:
        frequency = graph.get_edge_weight(item, neighbor)
        neighbor_frequencies.append((neighbor, frequency))
    
    # sort by frequency and return top n
    sorted_neighbors = sorted(neighbor_frequencies, key=_get_frequency, reverse=True)
    return sorted_neighbors[:top_n]

