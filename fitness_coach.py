import cv2
import numpy as np
import os
import random
import time
import keyboard
import threading
import csv
from datetime import datetime
from gtts import gTTS
from playsound import playsound
import mediapipe as mp

# ================== CONFIG ==================
REPS_PER_SET = 4
USE_CAMERA = False  # Start in Keyboard Mode
LOG_FILE = "session_log.csv"

# ================== AUDIO HANDLING ==================
AUDIO_DIR = "audio_cache"
os.makedirs(AUDIO_DIR, exist_ok=True)

def generate_audio(text, filename):
    path = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(path):
        tts = gTTS(text=text, lang="en")
        tts.save(path)
    return path

# ✅ Audio control
last_audio_played = ""
last_audio_time = 0
audio_lock = threading.Lock()

def play_audio_async(text, filename):
    global last_audio_played, last_audio_time
    current_time = time.time()
    if filename == last_audio_played and current_time - last_audio_time < 1.5:
        return
    last_audio_played = filename
    last_audio_time = current_time

    def _play():
        with audio_lock:
            path = generate_audio(text, filename)
            playsound(path)

    threading.Thread(target=_play, daemon=True).start()

# ✅ Pre-generate audios
for i in range(1, REPS_PER_SET + 1):
    generate_audio(f"Rep {i} done", f"rep_{i}.mp3")
    generate_audio(f"Rep {i} completed! Set done! Take a short break.", f"set_done_{i}.mp3")

generate_audio("Go lower!", "wrong_low.mp3")
generate_audio("Stand fully!", "wrong_up.mp3")

motivation_phrases = ["Hold it!", "Push through!", "Almost there!", "Stay strong!"]
for idx, phrase in enumerate(motivation_phrases):
    generate_audio(phrase, f"motivation_{idx}.mp3")

# ================== VARIABLES ==================
counter = 0
sets = 0
stage = "up"
last_rep_time = 0
last_key_time = 0
frame_skip = 0

# ================== MEDIAPIPE SETUP ==================
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_draw = mp.solutions.drawing_utils

def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return angle if angle <= 180 else 360 - angle

# ✅ Session Logger
def log_session(reps, sets):
    new_file = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["Date", "Total Reps", "Total Sets"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), reps, sets])
    print(f"✅ Session logged: {reps} reps, {sets} sets saved to {LOG_FILE}")

# ================== MAIN LOOP ==================
cap = None
frame = np.zeros((480, 640, 3), dtype=np.uint8)
print("⌨ Keyboard Mode Active. Press 'C' to toggle Camera Mode, 'Q' to quit.")

while True:
    if keyboard.is_pressed('c'):
        USE_CAMERA = not USE_CAMERA
        print("🔄 Mode switched to:", "Camera" if USE_CAMERA else "Keyboard")
        time.sleep(1)
        if cap:
            cap.release()
            cap = None
        if USE_CAMERA:
            cap = cv2.VideoCapture(0)

    # ================== CAMERA MODE ==================
    if USE_CAMERA:
        ret, frame = cap.read()
        if not ret:
            break

        frame_skip += 1
        if frame_skip % 2 != 0:
            pass
        else:
            h, w, _ = frame.shape
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(img_rgb)

            if results.pose_landmarks:
                lm = results.pose_landmarks.landmark
                hip = [lm[24].x * w, lm[24].y * h]
                knee = [lm[26].x * w, lm[26].y * h]
                ankle = [lm[28].x * w, lm[28].y * h]
                angle = calculate_angle(hip, knee, ankle)

                if stage == "up":
                    if 130 < angle < 150 and time.time() - last_rep_time > 2:
                        play_audio_async("Stand fully!", "wrong_up.mp3")
                        last_rep_time = time.time()
                    elif 90 < angle <= 130 and time.time() - last_rep_time > 2:
                        play_audio_async("Go lower!", "wrong_low.mp3")
                        last_rep_time = time.time()
                    elif angle <= 90:
                        stage = "down"
                        play_audio_async("Good! Now push yourself", "down.mp3")

                elif stage == "down" and angle > 150:
                    if time.time() - last_rep_time > 1.5:
                        counter += 1
                        stage = "up"
                        last_rep_time = time.time()
                        current_rep = counter % REPS_PER_SET or REPS_PER_SET

                        if current_rep >= REPS_PER_SET - 1:
                            phrase = random.choice(motivation_phrases)
                            idx = motivation_phrases.index(phrase)
                            play_audio_async(phrase, f"motivation_{idx}.mp3")

                        if counter % REPS_PER_SET == 0:
                            sets += 1
                            play_audio_async(f"Rep {current_rep} completed! Set {sets} done! Take a short break.",
                                             f"set_done_{current_rep}.mp3")
                        else:
                            play_audio_async(f"Rep {current_rep} done", f"rep_{current_rep}.mp3")

                mp_draw.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    # ================== KEYBOARD MODE ==================
    else:
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, "Keyboard Mode: R=Rep, M=Motivation, C=Camera Toggle, Q=Quit",
                    (20, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        current_time = time.time()

        if keyboard.is_pressed('r') and current_time - last_key_time > 1:
            last_key_time = current_time
            counter += 1
            current_rep = counter % REPS_PER_SET or REPS_PER_SET

            if current_rep >= REPS_PER_SET - 1:
                phrase = random.choice(motivation_phrases)
                idx = motivation_phrases.index(phrase)
                play_audio_async(phrase, f"motivation_{idx}.mp3")

            if counter % REPS_PER_SET == 0:
                sets += 1
                play_audio_async(f"Rep {current_rep} completed! Set {sets} done! Take a short break.",
                                 f"set_done_{current_rep}.mp3")
            else:
                play_audio_async(f"Rep {current_rep} done", f"rep_{current_rep}.mp3")

        if keyboard.is_pressed('m') and current_time - last_key_time > 1:
            last_key_time = current_time
            phrase = random.choice(motivation_phrases)
            idx = motivation_phrases.index(phrase)
            play_audio_async(phrase, f"motivation_{idx}.mp3")

    # ================== HUD ==================
    cv2.putText(frame, f'Sets: {sets}', (50, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 0), 3)
    cv2.putText(frame, f'Reps: {counter}', (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

    cv2.imshow("AI Fitness Coach (Press C to Toggle)", frame)

    if keyboard.is_pressed('q') or (cv2.waitKey(1) & 0xFF == ord('q')):
        break

# ================== CLEANUP & SESSION LOGGING ==================
if cap:
    cap.release()
cv2.destroyAllWindows()

log_session(counter, sets)  # ✅ Save session data to CSV
