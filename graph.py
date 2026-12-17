# ==================================================
# GRAPH USING ADJACENCY LIST
# ==================================================

from collections import deque


class Graph:

    def __init__(self):
        self.graph = {}

    # Add vertex
    def add_vertex(self, vertex):

        if vertex not in self.graph:
            self.graph[vertex] = []

    # Add edge
    def add_edge(self, vertex1, vertex2):

        self.add_vertex(vertex1)
        self.add_vertex(vertex2)

        self.graph[vertex1].append(vertex2)
        self.graph[vertex2].append(vertex1)

    # BFS traversal
    def bfs(self, start):

        if start not in self.graph:
            return []

        visited = set()
        queue = deque([start])
        result = []

        visited.add(start)

        while queue:

            vertex = queue.popleft()

            result.append(vertex)

            for neighbour in self.graph[vertex]:

                if neighbour not in visited:

                    visited.add(neighbour)
                    queue.append(neighbour)

        return result

    # Return adjacency list
    def get_adjacency_list(self):

        return self.graph