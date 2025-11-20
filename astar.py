import heapq
from config import ROWS, COLS
from ai_model import terrain_map, wind_map, BATTERY_LIMIT

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def get_penalty(x, y):
    terrain = terrain_map.get((x, y), 1)
    wind = wind_map.get((x, y), 1)
    return terrain * wind

def astar(grid, start, goal):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    battery_used = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            if battery_used[current] > BATTERY_LIMIT:
                print(f"Battery limit exceeded: {battery_used[current]:.2f} > {BATTERY_LIMIT}")
                return []
            print(f"Battery used for path: {battery_used[current]:.2f}")
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]

        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            neighbor = (current[0] + dx, current[1] + dy)

            if neighbor[0] < 0 or neighbor[0] >= COLS or neighbor[1] < 0 or neighbor[1] >= ROWS:
                continue
            if grid.get(neighbor) == 'obstacle':
                continue
            if dx != 0 and dy != 0:
                if grid.get((current[0] + dx, current[1])) == 'obstacle' or \
                        grid.get((current[0], current[1] + dy)) == 'obstacle':
                    continue

            base_cost = 1.4 if dx != 0 and dy != 0 else 1
            penalty = get_penalty(*neighbor)
            move_cost = base_cost * penalty
            tentative_g = g_score[current] + move_cost

            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                battery_used[neighbor] = battery_used[current] + move_cost
                f_score = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score, neighbor))
                came_from[neighbor] = current

    print("No path found within battery limit.")
    return []
