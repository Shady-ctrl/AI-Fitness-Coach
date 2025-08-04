# 🤖 AI Fitness Coach (Pose Detection & Voice Feedback)  

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Pose%20Estimation-orange)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)

An AI-powered **personal fitness assistant** that uses **pose detection** to track squats, detect bad form, count reps, and provide **voice feedback** for motivation.  
Also logs your workout sessions automatically to a CSV file for progress tracking.

---

## 🚀 Features
- ✅ **Real-time squat tracking** using MediaPipe Pose
- ✅ **Voice feedback** for each rep, set, and corrections
- ✅ **Bad form detection** – warns if you don't go low or stand fully
- ✅ **Motivation cues** only during last 2 reps
- ✅ **Keyboard Mode** for easy testing
- ✅ **Session logging** to `session_log.csv`

---

## 🛠️ Tech Stack
- **Python 3**
- **OpenCV** – video capture & processing  
- **MediaPipe** – pose detection  
- **gTTS + playsound** – voice feedback  
- **NumPy** – angle calculations  

---

