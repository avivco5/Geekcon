# Servo Control Functions Here
"""
from gpiozero import Servo
from time import sleep
from utils.logger import log_event

servo = Servo(17)

def send_salt():
    log_event("Activating servo for salt")
    servo.max()
    sleep(1)
    servo.min()
    sleep(1)

def send_pepper():
    log_event("Activating servo for pepper")
    servo.mid()
    sleep(1)
    servo.min()
    sleep(1)

def send_napkin():
    log_event("Activating servo for napkin")
    servo.mid()
    sleep(1)
    servo.min()
    sleep(1)
"""

from utils.logger import log_event
from time import sleep

def send_salt():
    log_event("MOCK: Simulating servo action for salt (servo.max)")
    sleep(1)

def send_pepper():
    log_event("MOCK: Simulating servo action for pepper (servo.mid)")
    sleep(1)

def send_napkin():
    log_event("MOCK: Simulating servo action for napkin (servo.mid)")
    sleep(1)
