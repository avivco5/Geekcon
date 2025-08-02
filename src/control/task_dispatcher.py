from control.servo_controller import send_salt, send_pepper, send_napkin
from utils.logger import log_event

def process_events(faces, gestures):
    for face in faces:
        if face["score"] < 0.8:
            log_event("Detected dirty face — sending napkin")
            send_napkin()
            return

    for gesture in gestures:
        if gesture == "request_salt":
            log_event("Detected hand gesture — sending salt")
            send_salt()
            return
        elif gesture == "request_pepper":
            log_event("Detected hand gesture — sending pepper")
            send_pepper()
        elif gesture == "request_napkin":
            log_event("Detected hand gesture — sending napkin")
            send_napkin()
            return

