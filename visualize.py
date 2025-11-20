def print_grid(grid, path, start, goal):
    for y in range(grid.height):
        row = ''
        for x in range(grid.width):
            if (x, y) == start:
                row += 'S '
            elif (x, y) == goal:
                row += 'G '
            elif (x, y) in path:
                row += '* '
            elif (x, y) in grid.obstacles:
                row += 'X '
            else:
                row += '. '
        print(row)
    print()
