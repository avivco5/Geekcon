import tkinter as tk
from tkinter import ttk
import cv2
import serial
import threading
import time
import pygame
from PIL import Image, ImageTk

# ===== הגדרות סריאל =====
SERIAL_PORT = "COM6"   # שנה לפי הפורט שלך
BAUD_RATE = 115200

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
except Exception as e:
    print("שגיאה בחיבור סריאל:", e)
    ser = None

def send_command(cmd):
    """שליחת פקודה לסריאל"""
    if ser and ser.is_open:
        ser.write(cmd.encode())
        print("נשלחה פקודה:", cmd)

# ===== הגדרות הגה =====
pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("⚠️ לא נמצא הגה מחובר")
    wheel = None
else:
    wheel = pygame.joystick.Joystick(0)
    wheel.init()
    print(f"הגה מזוהה: {wheel.get_name()}")

def wheel_loop():
    """לולאת קריאת ההגה ברקע"""
    while True:
        if wheel:
            pygame.event.pump()
            steer = wheel.get_axis(0)    # סיבוב הגה
            throttle = wheel.get_axis(1) # דוושה קדימה
            brake = wheel.get_axis(2)    # דוושה אחורה

            if throttle < -0.5:  # קדימה
                if steer < -0.3:
                    send_command("A")
                elif steer > 0.3:
                    send_command("D")
                else:
                    send_command("W")
            elif brake < -0.5:   # אחורה
                send_command("S")
            else:
                send_command("X")  # עצירה

        time.sleep(0.05)

# ===== מצלמה =====
cap = cv2.VideoCapture(0)

def update_frame():
    ret, frame = cap.read()
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        video_label.imgtk = imgtk
        video_label.configure(image=imgtk)
    video_label.after(20, update_frame)

# ===== GUI =====
root = tk.Tk()
root.title("שליטה ברכב")

video_label = tk.Label(root)
video_label.pack(padx=10, pady=10)

button_frame = ttk.Frame(root)
button_frame.pack(pady=10)

btn_siren = ttk.Button(button_frame, text="🚨 צ'קלקה", command=lambda: send_command("L"))
btn_siren.grid(row=0, column=0, padx=10)

btn_lift_up = ttk.Button(button_frame, text="⬆️ הרמה", command=lambda: send_command("U"))
btn_lift_up.grid(row=0, column=1, padx=10)

btn_lift_down = ttk.Button(button_frame, text="⬇️ הורדה", command=lambda: send_command("J"))
btn_lift_down.grid(row=0, column=2, padx=10)

update_frame()

# ===== לולאת ההגה ברקע =====
t = threading.Thread(target=wheel_loop, daemon=True)
t.start()

def on_closing():
    if ser and ser.is_open:
        ser.close()
    cap.release()
    root.destroy()
    pygame.quit()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
