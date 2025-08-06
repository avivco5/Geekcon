import cv2
import numpy as np
import json
import heapq

GRID_SIZE = 100

# Load Obstacles from JSON
with open('assets/photos/obstacles_yolo.json', 'r') as f:
    obstacles = json.load(f)['obstacles']

# --------- GRID & ASTAR FUNCTIONS ---------
def create_grid_map(image_shape, obstacles):
    grid = np.zeros((GRID_SIZE, GRID_SIZE), dtype=np.uint8)
    img_h, img_w = image_shape[:2]

    for obs in obstacles:
        x1 = int(obs['x'] * GRID_SIZE)
        y1 = int(obs['y'] * GRID_SIZE)
        x2 = int((obs['x'] + obs['width']) * GRID_SIZE)
        y2 = int((obs['y'] + obs['height']) * GRID_SIZE)
        grid[y1:y2, x1:x2] = 1

    return grid

def heuristic(a, b):
    return ((a[0] - b[0])**2 + (a[1] - b[1])**2) ** 0.5

def astar(grid, start, goal):
    neighbors = [(-1,0), (1,0), (0,-1), (0,1),
                 (-1,-1), (-1,1), (1,-1), (1,1)]
    close_set = set()
    came_from = {}
    gscore = {start:0}
    fscore = {start:heuristic(start, goal)}
    oheap = []

    heapq.heappush(oheap, (fscore[start], start))

    while oheap:
        current = heapq.heappop(oheap)[1]

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]

        close_set.add(current)
        for i, j in neighbors:
            neighbor = current[0] + i, current[1] + j
            tentative_g_score = gscore[current] + heuristic(current, neighbor)

            if 0 <= neighbor[0] < GRID_SIZE and 0 <= neighbor[1] < GRID_SIZE:
                if grid[neighbor[1]][neighbor[0]] == 1:
                    continue
            else:
                continue

            if neighbor in close_set and tentative_g_score >= gscore.get(neighbor, 0):
                continue

            if tentative_g_score < gscore.get(neighbor, float('inf')):
                came_from[neighbor] = current
                gscore[neighbor] = tentative_g_score
                fscore[neighbor] = tentative_g_score + heuristic(neighbor, goal)
                heapq.heappush(oheap, (fscore[neighbor], neighbor))

    return []

# --------- COORDINATE CONVERSIONS ---------
def img_to_grid(pt, img_shape):
    x = int(pt[0] / img_shape[1] * GRID_SIZE)
    y = int(pt[1] / img_shape[0] * GRID_SIZE)
    return (x, y)

def grid_to_img(pt, img_shape):
    x = int(pt[0] / GRID_SIZE * img_shape[1])
    y = int(pt[1] / GRID_SIZE * img_shape[0])
    return (x, y)

# --------- COLLISION DETECTION ---------
def check_line_collision(p1, p2, obstacles, img_shape):
    for obs in obstacles:
        x1 = int(obs['x'] * img_shape[1])
        y1 = int(obs['y'] * img_shape[0])
        x2 = int((obs['x'] + obs['width']) * img_shape[1])
        y2 = int((obs['y'] + obs['height']) * img_shape[0])
        rect = ((x1, y1), (x2, y2))

        if line_intersects_rect(p1, p2, rect):
            return True
    return False

def line_intersects_rect(p1, p2, rect):
    rect_lines = [
        ((rect[0][0], rect[0][1]), (rect[1][0], rect[0][1])),
        ((rect[1][0], rect[0][1]), (rect[1][0], rect[1][1])),
        ((rect[1][0], rect[1][1]), (rect[0][0], rect[1][1])),
        ((rect[0][0], rect[1][1]), (rect[0][0], rect[0][1]))
    ]
    for edge in rect_lines:
        if lines_intersect(p1, p2, edge[0], edge[1]):
            return True
    return False

def ccw(A, B, C):
    return (C[1]-A[1]) * (B[0]-A[0]) > (B[1]-A[1]) * (C[0]-A[0])

def lines_intersect(A, B, C, D):
    return ccw(A,C,D) != ccw(B,C,D) and ccw(A,B,C) != ccw(A,B,D)

# --------- MAIN PATH PLANNER FUNCTION ---------
def plan_dynamic_path(robot_pos, target_pos, frame_shape):
    if not check_line_collision(robot_pos, target_pos, obstacles, frame_shape):
        return [robot_pos, target_pos]

    grid = create_grid_map(frame_shape, obstacles)
    start_grid = img_to_grid(robot_pos, frame_shape)
    end_grid = img_to_grid(target_pos, frame_shape)
    path = astar(grid, start_grid, end_grid)

    optimized_path = [grid_to_img(path[0], frame_shape)]
    for i in range(1, len(path)):
        last_point = optimized_path[-1]
        current_point = grid_to_img(path[i], frame_shape)
        if not check_line_collision(last_point, current_point, obstacles, frame_shape):
            continue
        optimized_path.append(grid_to_img(path[i-1], frame_shape))
    optimized_path.append(grid_to_img(path[-1], frame_shape))

    return optimized_path

# Example test
if __name__ == "__main__":
    img = cv2.imread('assets/photos/your_image.jpg')
    robot = (100, 400)
    target = (800, 100)
    path = plan_dynamic_path(robot, target, img.shape)

    for i in range(1, len(path)):
        cv2.line(img, path[i-1], path[i], (0, 0, 255), 2)

    cv2.imshow("Dynamic Path", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
