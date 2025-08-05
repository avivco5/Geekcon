import cv2

print(f"OpenCV Version: {cv2.__version__}")

# ננסה לטעון מ־cv2.aruco ואם לא נמצא ננסה legacy.aruco
if hasattr(cv2, 'aruco'):
    aruco = cv2.aruco
elif hasattr(cv2, 'legacy'):
    aruco = cv2.legacy.aruco
else:
    raise ImportError("ArUco module not found in cv2")

try:
    aruco_dict = aruco.Dictionary_get(aruco.DICT_4X4_50)
    print("Successfully loaded ArUco Dictionary!")
except AttributeError as e:
    print(f"AttributeError: {e}")
