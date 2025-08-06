import cv2

# Load image
image_path = '../assets/photos/your_image.jpg'
image = cv2.imread(image_path)
clone = image.copy()

points = []

# Mouse callback function
def select_point(event, x, y, flags, param):
    global points
    if event == cv2.EVENT_LBUTTONDOWN:
        print(f"Point selected: ({x}, {y})")
        points.append((x, y))
        cv2.circle(image, (x, y), 5, (0, 0, 255), -1)

        if len(points) == 2:
            cv2.line(image, points[0], points[1], (255, 0, 0), 2)

# Show image and wait for clicks
cv2.namedWindow("Select Points")
cv2.setMouseCallback("Select Points", select_point)

while True:
    cv2.imshow("Select Points", image)
    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC to exit
        break

cv2.destroyAllWindows()

if len(points) == 2:
    print(f"Start Point: {points[0]}, End Point: {points[1]}")
    # כאן נריץ את ה-Path Planning בהמשך
else:
    print("Two points not selected!")
