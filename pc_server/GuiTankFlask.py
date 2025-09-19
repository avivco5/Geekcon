from flask import Flask, render_template_string, Response, request, redirect, url_for
import cv2
import serial
import time
import threading
import pygame

# ===== הגדרות סריאל =====
SERIAL_PORT = "COM33"   # שנה לפי הפורט שלך
BAUD_RATE = 115200

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"✅ נפתח חיבור ל-{SERIAL_PORT}")
except Exception as e:
    print(f"⚠️ שגיאה בחיבור סריאל: {e}")
    ser = None

def send_command(cmd):
    if ser and ser.is_open:
        ser.write(cmd.encode())
        ser.flush()
        print(f"➡️ נשלחה פקודה {cmd} ל-{SERIAL_PORT}")
    else:
        print(f"⚠️ לא נשלחה פקודה {cmd} – אין חיבור סריאל")


# ===== הגדרות ההגה (pygame) =====
pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("⚠️ לא נמצא הגה מחובר")
    wheel = None
else:
    wheel = pygame.joystick.Joystick(0)
    wheel.init()
    print(f"🎮 ההגה מזוהה: {wheel.get_name()}")

def wheel_loop():
    while True:
        if wheel:
            pygame.event.pump()
            steer = wheel.get_axis(0)
            throttle = wheel.get_axis(1)
            brake = wheel.get_axis(2)

            # ---- שליטה בנסיעה ----
            cmd = None
            if throttle < -0.5:
                if steer < -0.3:
                    cmd = "A"
                elif steer > 0.3:
                    cmd = "D"
                else:
                    cmd = "W"
            elif brake < -0.5:
                cmd = "S"
            else:
                cmd = "X"

            if cmd:
                print(f"🎮 נלחץ בהגה → {cmd}")
                send_command(cmd)

            # ---- כפתורים מיוחדים ----
            # הרמה
            if wheel.get_button(12):
                print("🎮 כפתור 12 → הרמה")
                send_command("U")
                time.sleep(0.25)  # אנטי-באונס

            # הורדה
            if wheel.get_button(13):
                print("🎮 כפתור 13 → הורדה")
                send_command("J")
                time.sleep(0.25)

            # צ'קלקה (כפתורים 4 או 5)
            if wheel.get_button(4) or wheel.get_button(5):
                print("🎮 כפתור 4/5 → צ'קלקה ל-3 שניות")
                send_command("L")        # הפעלה
                time.sleep(1.0)          # מחכה 3 שניות
                send_command("L")        # כיבוי
                print("🚨 צ'קלקה נכבתה")
                time.sleep(0.3)

        time.sleep(0.05)


# ===== מצלמה =====
cap = cv2.VideoCapture(0)

def gen_frames():
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# ===== Flask App =====
app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="he">
<head>
    <meta charset="UTF-8">
    <title>שליטה ברכב</title>
    <style>
        body { text-align: center; font-family: Arial; background: #222; color: #eee; }
        img { border: 3px solid #555; margin: 10px; }
        .btn { font-size: 20px; padding: 15px; margin: 5px; }
    </style>
</head>
<body>
    <h1>🚗 שליטה ברכב</h1>
    <img src="{{ url_for('video_feed') }}" width="640">
    <div>
        <form method="POST" action="/cmd">
            <button class="btn" name="cmd" value="W">קדימה (W)</button>
            <button class="btn" name="cmd" value="S">אחורה (S)</button>
            <button class="btn" name="cmd" value="A">שמאלה (A)</button>
            <button class="btn" name="cmd" value="D">ימינה (D)</button>
            <button class="btn" name="cmd" value="X">עצירה (X)</button>
        </form>
    </div>
    <div>
        <form method="POST" action="/cmd">
            <button class="btn" name="cmd" value="U">⬆️ הרמה</button>
            <button class="btn" name="cmd" value="J">⬇️ הורדה</button>
            <button class="btn" name="cmd" value="L">🚨 צ'קלקה</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/cmd', methods=['POST'])
def cmd():
    c = request.form.get("cmd", "")
    print(f"🌐 כפתור נלחץ ב-Web → {c}")
    send_command(c)
    return redirect(url_for('index'))

if __name__ == "__main__":
    # הפעלת לולאת ההגה בת'רד נפרד
    t = threading.Thread(target=wheel_loop, daemon=True)
    t.start()

    # הרצת שרת Flask
    app.run(host="0.0.0.0", port=5000, debug=False)
