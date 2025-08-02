from pc_server.utils.logger import log_event
from pc_server.utils.video_source import get_video_frame
from pc_server.vision_processor import process_frame
from pc_server.control_center import handle_events


import cv2

def main():
    log_event("System started.")

    # לבחור מקור וידאו: "usb" או "udp"
    video_source = "usb"
    frame_generator = get_video_frame(source=video_source)

    for frame in frame_generator:
        if frame is None:
            print("⚠ No frame received. Retrying...")
            continue

        # עיבוד תמונה: זיהוי פנים ומחוות
        faces, gestures = process_frame(frame)

        # קבלת החלטות ושליחת פקודות לרובוט
        handle_events(faces, gestures)

        # הצגת הוידאו לבדיקה
        cv2.imshow('Interactive Table', frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
