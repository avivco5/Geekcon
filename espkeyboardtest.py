import socket

ESP32_IP = "10.229.114.13"  # שים כאן את ה-IP שהודפס ב-Serial Monitor
PORT = 3333

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((ESP32_IP, PORT))
print(f"Connected to ESP32 at {ESP32_IP}:{PORT}")

try:
    while True:
        msg = input(">> ")  # מה לשלוח ל-ESP32
        if msg.lower() == "quit":
            break
        s.send(msg.encode())
finally:
    s.close()
    print("Connection closed.")
