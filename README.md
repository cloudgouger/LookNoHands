# LookNoHands: AI/ML-powered hand tracking 

LNH is an app with 3 main components

A. Camera Hand Tracking (main.py)

B. Cursor Emulation with hand tracking (mouse.py)

C. A WIP Game that can use hand tracking data for a VR-like experience

LNH component A is built as a plugin that allows you to integrate it into your own code. 

  It records hand data and uses it to calculate pinches, clenches, angles, and general hand-coordinate data using OpenCV and mediapipe. 
  
  Then, it sends that data over IPC. You can receive this data and use it in any language or library that allows UDP socket programming. 

B & C are built using data over IPC; As long as A is running in the background, B and C receive data from A and use it. 

B uses pynput to control a cursor and scroll up/down. 

C is a currently WIP game using pythonarcade that uses hand tracking data from A to control two cursors on a screen

Requirements for A:
- OpenCV (opencv-python)
- Mediapipe (mediapipe)
- Numpy (numpy)
  
Requirements for B:
- PyAutoGui (PyAutoGUI)
- pynput (pynput)
  
Requirements for C:
- Python Arcade (arcade)

This project is not vibecoded. To date, I have spent 13 hours and 16 minutes on this project
