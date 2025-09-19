# Receives UDP video stream from Raspberry Pi
import socket
import cv2
import numpy as np

UDP_PORT = 5000
BUFFER_SIZE = 65536

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('', UDP_PORT))

    print(f"Listening for UDP packets on port {UDP_PORT}...")

    while True:
        packet, _ = sock.recvfrom(BUFFER_SIZE)
        header_end = packet.find(b'|')
        if header_end == -1:
            continue  # חבילה לא חוקית

        cam_id = packet[:header_end].decode('utf-8')  # CAM0, CAM1 וכו'
        data = np.frombuffer(packet[header_end+1:], dtype=np.uint8)
        frame = cv2.imdecode(data, cv2.IMREAD_COLOR)

        if frame is not None:
            window_name = f"Camera {cam_id}"
            cv2.imshow(window_name, frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    sock.close()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
