import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import math
from PIL import Image, ImageDraw, ImageFont

pyautogui.FAILSAFE = False

# Webcam
cap = cv2.VideoCapture(0)

# MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# States
prev_x, prev_y = None, None
dragging = False
scroll_prev_y = 0
ui_active = False
prev_fist = False
current_word = "..."

# Fonts (emoji support)
font_path = "C:/Windows/Fonts/seguiemj.ttf"
font_big = ImageFont.truetype(font_path, 50)
font_small = ImageFont.truetype(font_path, 30)

# -------- TEXT DRAW --------
def draw_text(img, text, pos, font, color=(0,255,0)):
    img_pil = Image.fromarray(img)
    draw = ImageDraw.Draw(img_pil)
    draw.text(pos, text, font=font, fill=color)
    return np.array(img_pil)

# -------- WORD DETECTION --------
def get_word(hand):
    fingers = []

    fingers.append(hand.landmark[4].x < hand.landmark[3].x)
    fingers.append(hand.landmark[8].y < hand.landmark[6].y)
    fingers.append(hand.landmark[12].y < hand.landmark[10].y)
    fingers.append(hand.landmark[16].y < hand.landmark[14].y)
    fingers.append(hand.landmark[20].y < hand.landmark[18].y)

    total = fingers.count(True)

    if total == 5:
        return "HELLO ✋"
    elif fingers[0] and total == 1:
        return "YES 👍"
    elif fingers[1] and fingers[2]:
        return "PEACE ✌️"
    elif fingers[1] and total == 1:
        return "ONE ☝️"
    elif total == 0:
        return "FIST ✊"

    return "..."

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    if results.multi_hand_landmarks and results.multi_handedness:

        for idx, handedness in enumerate(results.multi_handedness):
            label = handedness.classification[0].label
            hand = results.multi_hand_landmarks[idx]

            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

            # ================= RIGHT HAND → SMOOTH TRACKPAD =================
            if label == "Right":
                frame_h, frame_w, _ = frame.shape

                pad_margin = 100
                x1, y1 = pad_margin, pad_margin
                x2, y2 = frame_w - pad_margin, frame_h - pad_margin

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

                cam_x = int(hand.landmark[8].x * frame_w)
                cam_y = int(hand.landmark[8].y * frame_h)

                inside = (x1 < cam_x < x2) and (y1 < cam_y < y2)

                if inside:
                    if prev_x is not None and prev_y is not None:
                        dx = cam_x - prev_x
                        dy = cam_y - prev_y

                        # Dead zone
                        if abs(dx) < 2: dx = 0
                        if abs(dy) < 2: dy = 0

                        # Acceleration (makes it feel like real mouse)
                        speed = math.hypot(dx, dy)
                        acceleration = 1 + (speed / 20)

                        dx = int(dx * acceleration)
                        dy = int(dy * acceleration)

                        pyautogui.moveRel(dx, dy)

                    prev_x = cam_x
                    prev_y = cam_y
                else:
                    prev_x, prev_y = None, None

            # ================= LEFT HAND → ACTIONS =================
            elif label == "Left":

                index_tip = hand.landmark[8]
                index_joint = hand.landmark[6]
                middle_tip = hand.landmark[12]
                middle_joint = hand.landmark[10]
                thumb_tip = hand.landmark[4]

                index_up = index_tip.y < index_joint.y
                middle_up = middle_tip.y < middle_joint.y

                # Pinch distance
                x1 = int(index_tip.x * 640)
                y1 = int(index_tip.y * 480)
                x2 = int(thumb_tip.x * 640)
                y2 = int(thumb_tip.y * 480)
                distance = math.hypot(x2 - x1, y2 - y1)

                # SCROLL
                if index_up and middle_up:
                    curr_y = int(index_tip.y * frame.shape[0])

                    if scroll_prev_y != 0:
                        diff = scroll_prev_y - curr_y
                        if abs(diff) > 5:
                            pyautogui.scroll(int(diff / 5))

                    scroll_prev_y = curr_y

                    if dragging:
                        pyautogui.mouseUp()
                        dragging = False

                else:
                    scroll_prev_y = 0

                    # CLICK
                    if distance < 30:
                        pyautogui.click()

                    # DRAG
                    if not index_up:
                        if not dragging:
                            pyautogui.mouseDown()
                            dragging = True
                    else:
                        if dragging:
                            pyautogui.mouseUp()
                            dragging = False

                # WORD + UI
                word = get_word(hand)
                current_word = word

                is_fist = (word == "FIST ✊")
                if is_fist and not prev_fist:
                    ui_active = not ui_active
                prev_fist = is_fist

    # MAIN WINDOW TEXT
    frame = draw_text(frame, current_word, (20, 30), font_small)
    cv2.imshow("Camera", frame)

    # UI WINDOW
    if ui_active:
        ui = np.zeros((300, 600, 3), dtype='uint8')
        ui = draw_text(ui, "hello python", (50, 50), font_small, (255,255,255))
        ui = draw_text(ui, current_word, (50, 150), font_big, (0,255,0))
        cv2.imshow("Gesture Translator", ui)
    else:
        try:
            cv2.destroyWindow("Gesture Translator")
        except:
            pass

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()