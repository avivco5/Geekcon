# Calculates target positions and sends commands to robot
from pc_server.utils.logger import log_event
from pc_server.robot_commander import send_robot_command

# הדמיה למיקום מקור קול (בפועל תבוא מרספברי)
def estimate_target_position():
    return {"x": 0.5, "y": 0.3}  # יחסי לשולחן

def handle_events(faces, gestures):
    target_position = estimate_target_position()

    for face in faces:
        if face["score"] < 0.8:
            log_event("Detected dirty face — sending napkin")
            send_robot_command("napkin", target_position)
            return

    for gesture in gestures:
        if gesture == "request_salt":
            log_event("Detected gesture — sending salt")
            send_robot_command("salt", target_position)
            return
        elif gesture == "request_pepper":
            log_event("Detected gesture — sending pepper")
            send_robot_command("pepper", target_position)
            return
        elif gesture == "request_napkin":
            log_event("Detected gesture — sending napkin")
            send_robot_command("napkin", target_position)
            return
