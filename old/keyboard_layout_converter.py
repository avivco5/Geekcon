import keyboard
import pyperclip
import time
import threading
import win32api
import win32con

hebrew_to_english = {
    'ק':'e','ר':'r','א':'t','ט':'y','ו':'u','ן':'i','ם':'o','פ':'p',
    'ש':'a','ד':'s','ג':'d','כ':'f','ע':'g','י':'h','ח':'j','ל':'k','ך':'l','ף':';',
    'ז':'z','ס':'x','ב':'c','ה':'v','נ':'b','מ':'n','צ':'m','ת':',','ץ':'.',
    ' ':' '
}

english_to_hebrew = {v: k for k, v in hebrew_to_english.items()}

hebrew_chars_set = set(hebrew_to_english.keys())
english_chars_set = set(hebrew_to_english.values())

def convert_mixed_text(text):
    converted = ""
    for char in text:
        if char in hebrew_chars_set:
            # If it's a Hebrew letter, convert to English
            converted += hebrew_to_english.get(char, char)
        elif char in english_chars_set:
            # If it's an English letter, convert to Hebrew
            converted += english_to_hebrew.get(char, char)
        else:
            # Leave symbols/numbers unchanged
            converted += char
    return converted

def press_ctrl_key(key):
    win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
    win32api.keybd_event(ord(key.upper()), 0, 0, 0)
    time.sleep(0.05)
    win32api.keybd_event(ord(key.upper()), 0, win32con.KEYEVENTF_KEYUP, 0)
    win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)

def on_f8_pressed():
    press_ctrl_key('a')
    time.sleep(0.4)
    press_ctrl_key('c')
    time.sleep(0.4)

    text = pyperclip.paste()
    if not text.strip():
        print("No text selected.")
        return

    print(f"Original Text: {text}")

    converted = convert_mixed_text(text)
    pyperclip.copy(converted)
    time.sleep(0.2)

    press_ctrl_key('v')

def hotkey_listener():
    keyboard.add_hotkey('F8', on_f8_pressed)
    keyboard.wait()

if __name__ == "__main__":
    threading.Thread(target=hotkey_listener, daemon=True).start()
    while True:
        time.sleep(1)
