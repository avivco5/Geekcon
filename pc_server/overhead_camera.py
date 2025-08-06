import cv2
import cv2.aruco as aruco
import numpy as np

# פתיחת מצלמת USB
camera = cv2.VideoCapture(0)  # תשנה ל-0/1 לפי החיבור

last_robot_position = {"x": None, "y": None, "angle": None, "tvec": None, "rvec": None}

def get_robot_position():
    return last_robot_position  # מחזיר את המיקום והזוית האחרונים שזוהו

# הגדרת ArUco Dictionary
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
try:
    parameters = aruco.DetectorParameters_create()  # Older versions
except AttributeError:
    parameters = aruco.DetectorParameters()         # Newer versions

# Camera Calibration — placeholder values! יש להחליף בערכים אמיתיים
camera_matrix = np.array([[800, 0, 320],
                          [0, 800, 240],
                          [0,   0,   1]], dtype=float)
dist_coeffs = np.zeros((5, 1))  # ללא עיוות עדשה לצורך דוגמה

def detect_robot_aruco_pose(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)

    if ids is not None:
        rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(corners, 0.05, camera_matrix, dist_coeffs)
        for i in range(len(ids)):
            # נניח שזה הרובוט (או לבדוק לפי ID אם תרצה)
            if hasattr(aruco, 'drawAxis'):
                aruco.drawAxis(frame, camera_matrix, dist_coeffs, rvecs[i], tvecs[i], 0.03)
            else:
                cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs, rvecs[i], tvecs[i], 0.03)

            aruco.drawDetectedMarkers(frame, corners)

            # חישוב מרכז
            c = corners[i][0]
            center = c.mean(axis=0).astype(int)

            # חישוב זווית Yaw מתוך rvec
            rotation_matrix, _ = cv2.Rodrigues(rvecs[i])
            yaw_rad = np.arctan2(rotation_matrix[1, 0], rotation_matrix[0, 0])
            yaw_deg = np.degrees(yaw_rad)

            return int(center[0]), int(center[1]), yaw_deg, tvecs[i][0], rvecs[i][0]

    return None, None, None, None, None

def generate_overhead_frames():
    global last_robot_position

    while True:
        success, frame = camera.read()
        if not success:
            continue

        x, y, angle, tvec, rvec = detect_robot_aruco_pose(frame)
        if x is not None and y is not None:
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
            cv2.putText(frame, f'Robot ({x},{y})', (x - 40, y - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(frame, f'Yaw: {int(angle)} deg', (x - 40, y + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

            # עדכון מיקום אחרון (נורמליזציה)
            last_robot_position["x"] = x / frame.shape[1]
            last_robot_position["y"] = y / frame.shape[0]
            last_robot_position["angle"] = angle
            last_robot_position["tvec"] = tvec.tolist()
            last_robot_position["rvec"] = rvec.tolist()

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
