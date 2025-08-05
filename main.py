from pc_server.utils.logger import log_event
from pc_server.utils.video_source import get_video_frame
from pc_server.vision_processor import process_frame
from pc_server.control_center import handle_events
from pc_server.overhead_camera import get_robot_position
from flask import Flask, Response
import cv2
import threading

app = Flask(__name__)

latest_frame = None
frame_lock = threading.Lock()

def process_frames():
    global latest_frame
    log_event("System started.")
    video_source = "udp"
    frame_generator = get_video_frame(source=video_source)

    for frame in frame_generator:
        if frame is None:
            continue

        faces, gestures, processed_frame = process_frame(frame)
        robot_position = get_robot_position()
        handle_events(faces, gestures, robot_position)

        with frame_lock:
            latest_frame = processed_frame.copy()

        cv2.imshow('Interactive Table', processed_frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cv2.destroyAllWindows()

def generate_mjpeg():
    global latest_frame
    while True:
        with frame_lock:
            if latest_frame is None:
                continue
            ret, buffer = cv2.imencode('.jpg', latest_frame)
            frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(generate_mjpeg(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    threading.Thread(target=process_frames, daemon=True).start()
    app.run(host='0.0.0.0', port=9000, debug=False)
