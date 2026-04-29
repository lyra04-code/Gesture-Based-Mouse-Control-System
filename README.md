# Gesture-Based Mouse Control System

This project presents a real-time gesture-based system that enables users to control a computer using hand movements. By leveraging computer vision techniques, the system replaces traditional input devices such as a mouse with intuitive hand gestures.

---

## Features

- Cursor movement using hand tracking  
- Click functionality using pinch gesture  
- Scrolling using two-finger gesture  
- Drag functionality through gesture hold  
- Real-time hand landmark detection using MediaPipe  
- Touchless human-computer interaction  

---

## Technologies Used

- Python  
- OpenCV – Video capture and image processing  
- MediaPipe – Hand tracking and landmark detection  
- PyAutoGUI – System control and mouse automation  
- Pillow – Rendering text for UI display  
- NumPy – Numerical operations  

---

## System Overview

The system operates in real time using the following steps:

1. Webcam captures video input  
2. MediaPipe detects 21 hand landmarks  
3. Gesture logic interprets finger positions  
4. Detected gestures are mapped to mouse actions  
5. Output is reflected as cursor movement and UI feedback  

---

## Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/gesture-mouse.git
cd gesture-mouse
