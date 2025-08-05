import cv2
import numpy as np

def main():
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Cannot open camera")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # המרה ל-HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # טווח צבע עור (צריך להתאים לתאורה שלך)
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

        # מסיכה לצבע עור
        mask = cv2.inRange(hsv, lower_skin, upper_skin)

        # ניקוי רעשים
        mask = cv2.erode(mask, np.ones((3,3), np.uint8), iterations=1)
        mask = cv2.dilate(mask, np.ones((3,3), np.uint8), iterations=2)
        mask = cv2.GaussianBlur(mask, (5,5), 100)

        # הצגת התוצאה
        cv2.imshow('Original', frame)
        cv2.imshow('Hand Mask', mask)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
