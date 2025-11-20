import pygame
import time
from config import WIDTH, HEIGHT, ROWS, COLS, CELL_SIZE
from astar import astar
from ai_model import predict_obstacle
from ai_model import predict_obstacle, store_path, retrieve_learned_path
from ai_model import generate_random_penalties, terrain_map, wind_map
grid = {}
generate_random_penalties(ROWS, COLS)
# Register terrain and wind cells in grid for visualization
for (x, y) in terrain_map:
    if (x, y) not in grid:
        grid[(x, y)] = 'terrain'
for (x, y) in wind_map:
    if (x, y) in grid and grid[(x, y)] == 'terrain':
        grid[(x, y)] = 'both'
    elif (x, y) not in grid:
        grid[(x, y)] = 'wind'

pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Drone Routing")

start = None
goal = None
path = []
drone_index = 0

def draw_button():
    button_rect = pygame.Rect(WIDTH - 150, HEIGHT - 50, 140, 40)
    pygame.draw.rect(win, (0, 120, 255), button_rect)
    font = pygame.font.SysFont(None, 24)
    text = font.render("Run AI", True, (255, 255, 255))
    win.blit(text, (WIDTH - 120, HEIGHT - 40))
    return button_rect

def draw_legend():
    font = pygame.font.SysFont(None, 20)
    labels = [
        ("Start", (0, 255, 0)),
        ("Goal", (255, 0, 0)),
        ("Obstacle", (0, 0, 0)),
        ("Wind", (135, 206, 250)),
        ("Terrain", (139, 69, 19)),
        ("Both", (128, 0, 128)),
        ("Path", (0, 0, 255)),
    ]
    for i, (label, color) in enumerate(labels):
        pygame.draw.rect(win, color, (10, HEIGHT - 150 + i * 20, 15, 15))
        text = font.render(label, True, (0, 0, 0))
        win.blit(text, (30, HEIGHT - 150 + i * 20))

def draw_grid():
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(win, (200, 200, 200), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(win, (200, 200, 200), (0, y), (WIDTH, y))

def draw_cells():
    for (x, y), value in grid.items():
        if value == 'obstacle':
            color = (0, 0, 0)
        elif value == 'start':
            color = (0, 255, 0)
        elif value == 'goal':
            color = (255, 0, 0)
        elif value == 'both':
            color = (128, 0, 128)  # Purple
        elif value == 'terrain':
            color = (139, 69, 19)  # Brown
        elif value == 'wind':
            color = (135, 206, 250)  # Light blue
        else:
            color = (0, 0, 255)  # Default path cell
        pygame.draw.rect(win, color, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

def draw_drone():
    if path and 0 <= drone_index < len(path):
        x, y = path[drone_index]
        pygame.draw.circle(win, (255, 255, 0), (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2), CELL_SIZE // 3)

def get_cell(pos):
    x, y = pos
    return x // CELL_SIZE, y // CELL_SIZE

clock = pygame.time.Clock()
run = True
while run:
    win.fill((255, 255, 255))
    draw_cells()
    draw_grid()
    draw_drone()
    button_rect = draw_button()
    draw_legend()
    pygame.display.update()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos

            # Check if Run AI button was clicked
            if button_rect.collidepoint(mouse_pos):
                if path:
                    print("Run AI button clicked")
                    for cell in path[1:-1]:
                        print(f"Checking cell: {cell}")
                        if predict_obstacle(*cell):
                            grid[cell] = 'obstacle'
                            print(f"AI predicted obstacle at {cell}")
                            path =astar(grid,start, goal)
                            if path:
                                store_path(start,goal, path)
                            else:
                                print("A* failed. Invoking AI memory for fallback path...")
                                path =retrieve_learned_path(start,goal)
                                if path:
                                    print("Using learned path from memory.")
                                else:
                                    print("No path found and no learned path available.")
                                    path=[]
                            drone_index = 0
                            break
                else:
                    print("No path to evaluate. Set start and goal first.")

            # Otherwise, treat as grid click
            else:
                cell = get_cell(mouse_pos)
                if cell not in grid:
                    if not start:
                        start = cell
                        grid[cell] = 'start'
                    elif not goal:
                        goal = cell
                        grid[cell] = 'goal'
                    else:
                        grid[cell] = 'obstacle'
                    if start is not None and goal is not None:
                        path = astar(grid, start, goal)
                        if path:
                            store_path(start,goal,path)
                        else:
                            print("A* failed. Invoking AI memory for fallback path...")
                            path=retrieve_learned_path(start,goal)
                            if path:
                                print("Using learned path from memory.")
                            else:
                                print("No path found and no learned path available.")
                                path=[]
                    else:
                        print("Start or goal not set. Cannot run A*.")

                    print("Computed path",path)
                    drone_index = 0


        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                grid = {}
                start = None
                goal = None
                path = []
                drone_index = 0
                generate_random_penalties(ROWS, COLS)
                for (x, y) in terrain_map:
                    grid[(x, y)] = 'terrain'
                for (x, y) in wind_map:
                    if grid.get((x, y)) == 'terrain':
                        grid[(x, y)] = 'both'
                    else:
                        grid[(x, y)] = 'wind'
                print("Grid reset.")

    # Animate drone movement
    if path and drone_index < len(path) - 1:
        drone_index += 1
        time.sleep(0.1)
        clock.tick(60)
