from collections import deque
import networkx as nx

# ============================================================
# Побудова графа на основі зображення
# ============================================================

G = nx.DiGraph()

# Оскільки алгоритм працює лише з одним входом та одним виходом, я додала до початку уявний вузол S
# та уявний стік в кінці кожного вузла

edges = [
    ('S',  'T1', 10**9), ('S',  'T2', 10**9),
    ('T1', 'W1', 25), ('T1', 'W2', 20), ('T1', 'W3', 15),
    ('T2', 'W3', 15), ('T2', 'W4', 30), ('T2', 'W2', 10),
    ('W1', 'M1', 15), ('W1', 'M2', 10), ('W1', 'M3', 20),
    ('W2', 'M4', 15), ('W2', 'M5', 10), ('W2', 'M6', 25),
    ('W3', 'M7', 20), ('W3', 'M8', 15), ('W3', 'M9', 10),
    ('W4', 'M10', 20), ('W4', 'M11', 10), ('W4', 'M12', 15),
    ('W4', 'M13', 5),  ('W4', 'M14', 10),
    *[(f'M{i}', 'SINK', 10**9) for i in range(1, 15)],
]

for u, v, cap in edges:
    G.add_edge(u, v, capacity=cap)


# ============================================================
# Алгоритм ЕДМОНДСА-КАРПА
# ============================================================

# Будую BFS алгоритм для роботи зі шляхами на кожній ітерації алгоритму Едмондса-Карпа

def bfs(graph, source, sink, parent):
    """BFS — шукає найкоротший шлях у залишковій мережі."""
    visited = {source}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in sorted(graph.neighbors(u)):
            residual = graph[u][v]['capacity'] - graph[u][v].get('flow', 0)
            if v not in visited and residual > 0:
                visited.add(v)
                parent[v] = u
                if v == sink:
                    return True
                queue.append(v)
    return False

# Власне алгоритм Едмондса-Карпа
def edmonds_karp(graph, source, sink):
    """Алгоритм Едмондса-Карпа"""
    for u, v in list(graph.edges()):
        graph[u][v]['flow'] = 0
        if not graph.has_edge(v, u):
            graph.add_edge(v, u, capacity=0, flow=0)
    
    # Підготовка змінних для збереження результатів
    max_flow = 0
    iteration = 0

    print("=" * 58)
    print("Покроковий розрахунок (алгоритм Едмондса-Карпа)")
    print("=" * 58)

    # Запускаю безкінечний луп для перевірки кожного шляху та додавання їх до результатів
    while True:
        parent = {}
        if not bfs(graph, source, sink, parent):
            break

        path_flow, node, path = float('inf'), sink, []
        while node != source:
            prev = parent[node]
            path.append(node)
            residual = graph[prev][node]['capacity'] - graph[prev][node]['flow']
            #  При кожній ітерації переглядаю обмеження кожної ділянки, так зване вузьке місце
            path_flow = min(path_flow, residual)
            node = prev
        path.append(source)
        path.reverse()
 
        iteration += 1
        print(f"\nІтерація {iteration}:")
        print(f"  Шлях: {' → '.join(path)}")
        print(f"  Вузьке місце (bottleneck): {path_flow} од.")

        node = sink
        while node != source:
            prev = parent[node]
            graph[prev][node]['flow'] += path_flow
            graph[node][prev]['flow'] -= path_flow
            node = prev

        # Додаю результати до максимального потоку
        max_flow += path_flow
 
    print(f"\n{'=' * 58}")
    print(f"  ✓ МАКСИМАЛЬНИЙ ПОТІК = {max_flow} одиниць")
    print(f"{'=' * 58}")
    return max_flow
 
# ============================================================
# РЕЗУЛЬТАТИ
# ============================================================

max_flow = edmonds_karp(G, 'S', 'SINK')
 
label = {
    'T1':'Термінал 1','T2':'Термінал 2',
    'W1':'Склад 1','W2':'Склад 2','W3':'Склад 3','W4':'Склад 4',
    **{f'M{i}': f'Магазин {i}' for i in range(1, 15)}
}
 
print("\n Потоки по складах:")
print(f"  {'Склад':<10} {'Магазин':<12} {'Потік':>6} / {'Ємність':>6}")
print("  " + "-" * 38)
for w in ['W1','W2','W3','W4']:
    for u, v, d in G.edges(w, data=True):
        f, c = d.get('flow', 0), d['capacity']
        if c > 0:
            status = "✓ повна" if f == c else ("✕ не використана" if f == 0 else "~ часткова")
            print(f"  {label[w]:<10} {label[v]:<12} {f:>6} / {c:>6}  {status}")
 
# Зведена таблиця по терміналах
print("\n Зведена таблиця: Термінал → Магазин")
print(f"  {'Термінал':<13} {'Магазин':<12} {'Потік':>6}  {'Маршрут'}")
print("  " + "-" * 52)
 
for terminal, warehouses_list in [('T1',['W1','W2','W3']), ('T2',['W3','W4','W2'])]:
    t_total = 0
    for w in warehouses_list:
        if not G.has_edge(terminal, w):
            continue
        t_flow = G[terminal][w].get('flow', 0)
        if t_flow == 0:
            continue
        w_out = sum(G[w][m].get('flow',0) for m in G.neighbors(w) if G[w][m]['capacity'] > 0)
        for m in sorted(G.neighbors(w)):
            if not m.startswith('M'):
                continue
            shop_flow = G[w][m].get('flow', 0)
            if shop_flow == 0:
                continue
            # Пропорційний розподіл потоку терміналу
            contrib = round(t_flow * shop_flow / w_out) if w_out > 0 else 0
            t_total += contrib
            print(f"  {label[terminal]:<13} {label[m]:<12} {contrib:>6}  {label[terminal]} → {label[w]} → {label[m]}")
    print(f"  {'  Разом ' + label[terminal]:<26} {t_total:>6}")
    print()
 
print(f"  {'Загальний максимальний потік':.<35} {max_flow:>6}")