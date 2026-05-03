import customtkinter as ctk
import heapq

GRID_SIZE = 10
CELL_SIZE = 50

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Busqueda Heurística")
        self.geometry("800x600")

        self.algorithm = None
        self.start = None
        self.end = None

        self.grid_data = [[{"wall": False} for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

        self.grid_columnconfigure(1, weight=1)

        # Panel
        panel = ctk.CTkFrame(self, width=200)
        panel.grid(row=0, column=0, sticky="ns")

        ctk.CTkLabel(panel, text="Algoritmo").pack(pady=10)

        ctk.CTkButton(panel, text="A*", command=self.set_astar).pack(pady=5)
        ctk.CTkButton(panel, text="Voraz", command=self.set_greedy).pack(pady=5)

        ctk.CTkButton(panel, text="Ejecutar", command=self.run).pack(pady=20)
        ctk.CTkButton(panel, text="Limpiar", command=self.clear).pack(pady=5)

        self.status = ctk.CTkLabel(panel, text="Selecciona algoritmo")
        self.status.pack(pady=10)

        # Grilla
        self.canvas = ctk.CTkCanvas(self, width=GRID_SIZE*CELL_SIZE, height=GRID_SIZE*CELL_SIZE)
        self.canvas.grid(row=0, column=1)

        self.canvas.bind("<Button-1>", self.click)

        self.draw_grid()

    
    # Interfaz

    def set_astar(self):
        self.algorithm = "astar"
        self.status.configure(text="A* seleccionado")

    def set_greedy(self):
        self.algorithm = "greedy"
        self.status.configure(text="Voraz seleccionado")

    def clear(self):
        self.start = None
        self.end = None
        self.grid_data = [[{"wall": False} for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.draw_grid()
        self.status.configure(text="Limpiado")

    # dibujar grilla

    def draw_grid(self):
        self.canvas.delete("all")

        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                x1 = j * CELL_SIZE
                y1 = i * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                color = "white"

                if self.grid_data[i][j]["wall"]:
                    color = "black"

                if self.start == (i, j):
                    color = "green"

                if self.end == (i, j):
                    color = "red"

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")

    def click(self, event):
        if not self.algorithm:
            self.status.configure(text="Primero elige algoritmo")
            return

        row = event.y // CELL_SIZE
        col = event.x // CELL_SIZE

        if not self.start:
            self.start = (row, col)
        elif not self.end:
            self.end = (row, col)
        else:
            self.grid_data[row][col]["wall"] = True

        self.draw_grid()

    # algoritmos
    def heuristic(self, a, b):
        return abs(a[0]-b[0]) + abs(a[1]-b[1])

    def neighbors(self, node):
        dirs = [(1,0),(-1,0),(0,1),(0,-1)]
        result = []
        for d in dirs:
            r = node[0]+d[0]
            c = node[1]+d[1]
            if 0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE:
                if not self.grid_data[r][c]["wall"]:
                    result.append((r,c))
        return result

    def reconstruct(self, came_from, current):
        path = []
        while current in came_from:
            path.append(current)
            current = came_from[current]
        return path

    # A*
    def a_star(self):
        open_list = []
        heapq.heappush(open_list, (0, self.start))

        came_from = {}
        g = {self.start: 0}
        closed = set()

        while open_list:
            current = heapq.heappop(open_list)[1]

            if current in closed:
                continue

            if current == self.end:
                return self.reconstruct(came_from, current)

            closed.add(current)

            for n in self.neighbors(current):
                temp_g = g[current] + 1

                if n not in g or temp_g < g[n]:
                    came_from[n] = current
                    g[n] = temp_g
                    f = temp_g + self.heuristic(n, self.end)
                    heapq.heappush(open_list, (f, n))

        return []

    # Voraz
    def greedy(self):
        open_list = []
        heapq.heappush(open_list, (self.heuristic(self.start, self.end), self.start))

        came_from = {}
        visited = set()

        while open_list:
            current = heapq.heappop(open_list)[1]

            if current in visited:
                continue

            if current == self.end:
                return self.reconstruct(came_from, current)

            visited.add(current)

            neighbors = self.neighbors(current)

            
            neighbors.sort(key=lambda n: self.heuristic(n, self.end))

            for n in neighbors:
                if n not in visited and n not in came_from:
                    came_from[n] = current
                    heapq.heappush(open_list, (self.heuristic(n, self.end), n))

        return []

   
    def run(self):
        if not self.start or not self.end:
            self.status.configure(text="Falta inicio o fin")
            return

        self.draw_grid()  # limpia visual antes

        if self.algorithm == "astar":
            path = self.a_star()
        else:
            path = self.greedy()

        print("distancia recorrida:", len(path)) 

        for (r, c) in path:
            if (r, c) != self.start and (r, c) != self.end:
                self.canvas.create_rectangle(
                    c*CELL_SIZE, r*CELL_SIZE,
                    c*CELL_SIZE + CELL_SIZE, r*CELL_SIZE + CELL_SIZE,
                    fill="blue"
                )

# correr aplicativo
app = App()
app.mainloop()