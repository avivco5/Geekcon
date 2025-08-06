import socket
import cv2
import numpy as np
from flask import Flask, Response, render_template_string

UDP_IP = "0.0.0.0"
UDP_PORT = 5000
BUFFER_SIZE = 65536

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>UDP Video Stream</title>
</head>
<body>
    <h1>UDP Stream from Raspberry Pi</h1>
    <img src="{{ url_for('video_feed') }}" width="640" height="480">
</body>
</html>
"""

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
sock.settimeout(0.5)

def receive_udp_frames():
    while True:
        try:
            packet, addr = sock.recvfrom(BUFFER_SIZE)
            header_end = packet.find(b'|')
            if header_end == -1:
                continue  # Invalid packet, skip

            cam_id = packet[:header_end].decode('utf-8')
            jpeg_data = packet[header_end+1:]
            frame = cv2.imdecode(np.frombuffer(jpeg_data, dtype=np.uint8), cv2.IMREAD_COLOR)

            if frame is not None:
                ret, buffer = cv2.imencode('.jpg', frame)
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        except socket.timeout:
            continue
        except Exception as e:
            print(f"Error: {e}")
            continue

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/video_feed')
def video_feed():
    return Response(receive_udp_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)
