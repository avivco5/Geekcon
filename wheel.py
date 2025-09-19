import pygame, time

pygame.init()
pygame.joystick.init()

wheel = pygame.joystick.Joystick(0)
wheel.init()

print(f"הגה מזוהה: {wheel.get_name()}")

while True:
    pygame.event.pump()
    for i in range(wheel.get_numbuttons()):
        if wheel.get_button(i):
            print(f"נלחץ כפתור {i}")
    time.sleep(0.1)
