import cv2

def get_aruco_module():
    print(f"[load_aruco.py] OpenCV Version: {cv2.__version__}")
    if hasattr(cv2, 'aruco'):
        print("[load_aruco.py] ArUco module is available.")
        return cv2.aruco
    else:
        raise ImportError("cv2.aruco module is not available!")
