import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# אתחול ה־Hands Detector פעם אחת
hand_detector = mp_hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.6)

def detect_hand_gesture(frame):
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hand_detector.process(rgb_frame)

    gestures = []

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
            ring_tip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
            pinky_tip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]

            index_pip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_PIP]
            middle_pip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_PIP]
            ring_pip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_PIP]
            pinky_pip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_PIP]

            # בקשת מלח: אגודל ואצבע קרובים בגובה
            if abs(thumb_tip.y - index_tip.y) < 0.05:
                gestures.append("request_salt")

            # בקשת פלפל: סימן וי באצבעות
            index_open = index_tip.y < index_pip.y - 0.05
            middle_open = middle_tip.y < middle_pip.y - 0.05
            ring_closed = abs(ring_tip.y - ring_pip.y) < 0.05
            pinky_closed = abs(pinky_tip.y - pinky_pip.y) < 0.05

            if index_open and middle_open and ring_closed and pinky_closed:
                gestures.append("request_pepper")

            # בקשת מפית: יד מורמת למעלה
            wrist_y = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].y
            if wrist_y < 0.3:
                gestures.append("request_napkin")

    return gestures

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

        gestures = detect_hand_gesture(frame)

        # הצגת המחוות המזוהות על המסך
        for i, gesture in enumerate(gestures):
            cv2.putText(frame, gesture, (10, 30 + i * 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.imshow('Hand Gesture Detection', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
