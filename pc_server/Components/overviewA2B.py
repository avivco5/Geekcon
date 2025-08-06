import cv2
import numpy as np
import os
import json
import heapq

GRID_SIZE = 100
PHOTO_PATH = '../assets/photos/your_image.jpg'
OBSTACLES_JSON = 'assets/photos/obstacles_yolo.json'

# ------------------ GRID & ASTAR FUNCTIONS ------------------
def create_grid_map(image_shape, obstacles):
    grid = np.zeros((GRID_SIZE, GRID_SIZE), dtype=np.uint8)
    img_h, img_w = image_shape[:2]

    for obs in obstacles:
        x1 = int(obs['x'] * GRID_SIZE)
        y1 = int(obs['y'] * GRID_SIZE)
        x2 = int((obs['x'] + obs['width']) * GRID_SIZE)
        y2 = int((obs['y'] + obs['height']) * GRID_SIZE)
        grid[y1:y2, x1:x2] = 1  # Occupied cells

    return grid

def heuristic(a, b):
    # Euclidean Distance
    return ((a[0] - b[0])**2 + (a[1] - b[1])**2) ** 0.5

def astar(grid, start, goal):
    # 8-directional movement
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

def img_to_grid(pt, img_shape):
    x = int(pt[0] / img_shape[1] * GRID_SIZE)
    y = int(pt[1] / img_shape[0] * GRID_SIZE)
    return (x, y)

def grid_to_img(pt, img_shape):
    x = int(pt[0] / GRID_SIZE * img_shape[1])
    y = int(pt[1] / GRID_SIZE * img_shape[0])
    return (x, y)

# ------------------ MOUSE CLICK TO GET A & B ------------------
points = []
def select_point(event, x, y, flags, param):
    global points
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))
        cv2.circle(param, (x, y), 5, (0, 0, 255), -1)

# ------------------ MAIN FLOW ------------------
# Load image and obstacles
image = cv2.imread(PHOTO_PATH)
with open(OBSTACLES_JSON, 'r') as f:
    obstacles = json.load(f)['obstacles']

# Select Points A & B
cv2.namedWindow("Select Start & End")
cv2.setMouseCallback("Select Start & End", select_point, image)

while True:
    cv2.imshow("Select Start & End", image)
    if len(points) == 2:
        cv2.line(image, points[0], points[1], (255, 0, 0), 2)
        break
    if cv2.waitKey(1) & 0xFF == 27:
        break

cv2.destroyAllWindows()

if len(points) != 2:
    print("Did not select two points.")
    exit()

# Create grid with obstacles
grid = create_grid_map(image.shape, obstacles)

# Convert points to grid coordinates
start_grid = img_to_grid(points[0], image.shape)
end_grid = img_to_grid(points[1], image.shape)

# Run A* path planning
path = astar(grid, start_grid, end_grid)

# Draw Obstacles
for obs in obstacles:
    x1 = int(obs['x'] * image.shape[1])
    y1 = int(obs['y'] * image.shape[0])
    x2 = int((obs['x'] + obs['width']) * image.shape[1])
    y2 = int((obs['y'] + obs['height']) * image.shape[0])
    color = (0, 255, 0) if obs.get('source') == 'yolo' else (0, 255, 255)
    label = obs['class_name']
    cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
    cv2.putText(image, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

# Draw path on image
for i in range(1, len(path)):
    pt1 = grid_to_img(path[i-1], image.shape)
    pt2 = grid_to_img(path[i], image.shape)
    cv2.line(image, pt1, pt2, (0, 0, 255), 2)

cv2.imshow("Path Planning Result", image)
cv2.waitKey(0)
cv2.destroyAllWindows()

# Save to output file
cv2.imwrite('../assets/photos/output_path.jpg', image)
