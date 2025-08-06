"""
import socket
import json
import RPi.GPIO as GPIO
import time
import math

# ---------------- GPIO SETUP ----------------
GPIO.setmode(GPIO.BCM)

MOTORS = {
    'left_front':  {'in1': 17, 'in2': 18, 'en': 27},
    'left_back':   {'in1': 22, 'in2': 23, 'en': 24},
    'right_front': {'in1': 5,  'in2': 6,  'en': 13},
    'right_back':  {'in1': 19, 'in2': 26, 'en': 21},
}

for motor in MOTORS.values():
    GPIO.setup(motor['in1'], GPIO.OUT)
    GPIO.setup(motor['in2'], GPIO.OUT)
    GPIO.setup(motor['en'], GPIO.OUT)
    motor['pwm'] = GPIO.PWM(motor['en'], 100)
    motor['pwm'].start(0)

def set_motor(motor, direction, speed=50):
    GPIO.output(motor['in1'], GPIO.HIGH if direction == 'forward' else GPIO.LOW)
    GPIO.output(motor['in2'], GPIO.LOW if direction == 'forward' else GPIO.HIGH)
    motor['pwm'].ChangeDutyCycle(speed)

def stop_all():
    for m in MOTORS.values():
        GPIO.output(m['in1'], GPIO.LOW)
        GPIO.output(m['in2'], GPIO.LOW)
        m['pwm'].ChangeDutyCycle(0)

def move_forward(duration=1):
    for name, m in MOTORS.items():
        set_motor(m, 'forward', 50)
    time.sleep(duration)
    stop_all()

def rotate_left(duration=0.5):
    set_motor(MOTORS['left_front'], 'backward')
    set_motor(MOTORS['left_back'],  'backward')
    set_motor(MOTORS['right_front'], 'forward')
    set_motor(MOTORS['right_back'],  'forward')
    time.sleep(duration)
    stop_all()

def rotate_right(duration=0.5):
    set_motor(MOTORS['left_front'], 'forward')
    set_motor(MOTORS['left_back'],  'forward')
    set_motor(MOTORS['right_front'], 'backward')
    set_motor(MOTORS['right_back'],  'backward')
    time.sleep(duration)
    stop_all()

# ---------------- UDP SERVER ----------------
UDP_IP = "0.0.0.0"
UDP_PORT = 6000

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

print(f"Listening on UDP {UDP_PORT}...")

def handle_command(command):
    action = command.get("action")
    target = command.get("target", {})

    if action == "navigate":
        angle = target.get("angle_diff", 0)

        print(f"Navigating. Angle diff: {angle}")
        if angle > 15:
            rotate_right()
        elif angle < -15:
            rotate_left()
        move_forward(1.5)

    elif action == "salt":
        print("Delivering salt")
        move_forward(1)

    elif action == "pepper":
        print("Delivering pepper")
        rotate_right(0.3)
        move_forward(1)

    elif action == "napkin":
        print("Delivering napkin")
        rotate_left(0.3)
        move_forward(1)

    else:
        print(f"Unknown action: {action}")

try:
    while True:
        data, addr = sock.recvfrom(1024)
        try:
            message = json.loads(data.decode('utf-8'))
            print(f"Received: {message}")
            handle_command(message)
        except json.JSONDecodeError:
            print("Invalid JSON")

except KeyboardInterrupt:
    print("Stopping...")
finally:
    stop_all()
    GPIO.cleanup()
"""