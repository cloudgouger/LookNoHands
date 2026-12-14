import numpy as np
import json
import time
import cv2 as cv
import mediapipe as mp
import socket
import math
from queue import Queue
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision import drawing_utils as mp_tasks_drawing


dataServer = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


frameQueue = Queue(maxsize=4)
#overlaidImage = cv.imread('shopping.jpg')
#overlaidImage = cv.resize(overlaidImage, (50, 50))
isPinched = False

def printResults(result: HandLandmarkerResult, output_image: mp.Image, timestamp_ms: int):
    global isPinched
    pinch = False
    landmarkedImage = output_image.numpy_view().copy()
    blackImage = output_image.numpy_view().copy()
    blackImage = np.zeros_like(landmarkedImage)
    if result.hand_landmarks and result.handedness:
        #windowH, windowW, _ = landmarkedImage.shape
        for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
            mp_tasks_drawing.draw_landmarks(blackImage, landmarks, mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS)   
            angleX = landmarks[9].x - landmarks[0].x
            angleY = landmarks[9].y - landmarks[0].y
            angle = math.degrees(math.atan2(angleY, angleX)) + 90


            xInterp = np.interp(landmarks[9].x, [0.38, 0.88], [0, 1])


            yInterp = np.interp(landmarks[9].y, [0.42, 0.82], [0, 1])
            #print(f"{landmarks[9].x}, {landmarks[9].y}")
            print(f"\033[91m NORMALIZED CALIBRATED X: \033[0m {xInterp}, \n \033[91m NORMALIZED UNCALIBRATED Y: \033[0m {yInterp}")
            if landmarks[8].y > landmarks[5].y and landmarks[12].y > landmarks[9].y and landmarks[16].y > landmarks[13].y and landmarks[20].y > landmarks[17].y:
                trigger = True
                print("\033[94m fist clenched (scroll up/down) \033[0m")
            else: trigger = False
            if not isPinched:
                if np.linalg.norm(landmarks[8].y - landmarks[4].y) < 0.021:
                    pinch = True
                    isPinched = True
                    print("\033[94m fingers pinched (click) \033[0m")
                    #print(f"Pinched {np.linalg.norm(landmarks[8].y - landmarks[4].y)}")
            elif np.linalg.norm(landmarks[8].y - landmarks[4].y) > 0.05 : pinch = False; isPinched = False
            if pinch == True and trigger == True:
                pinch = False
            #print(trigger)
            data = {"type": handedness[0].category_name, "x": xInterp, "y": yInterp, "angle": angle, "trigger": trigger, "pinch": pinch}

            try:
                dataServer.sendto((json.dumps(data)).encode(), ("127.0.0.1", 8000))
            except:
                print("transfer failed")
    if not frameQueue.full():
        frameQueue.put(blackImage)

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
HandLandmarkerResult = mp.tasks.vision.HandLandmarkerResult
VisionRunningMode = mp.tasks.vision.RunningMode
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="/Users/cloudgouger/Documents/personalProjects/tunnelML/hand_landmarker.task"),
    running_mode=VisionRunningMode.LIVE_STREAM,
    result_callback=printResults,
    num_hands=2,
    min_tracking_confidence=0.8
    )


camCap = cv.VideoCapture(0)
if not camCap.isOpened():
    print("Failed to open camera")
with HandLandmarker.create_from_options(options) as landmarker:
    while True:
        currentTimestamp = int(time.time() * 1000)
        #.read gives you a tuple with the true or false value and the actual frame
        ret, frame = camCap.read()
        if not ret:
            break
        flippedFrame = cv.flip(frame, 1)
        mpFrame = mp.Image(image_format=mp.ImageFormat.SRGB, data=flippedFrame)
        landmarker.detect_async(mpFrame, currentTimestamp)
        if not frameQueue.empty():
            landmarkedImage = frameQueue.get()
            cv.imshow('carrot', landmarkedImage)
        if cv.waitKey(25) & 0xFF == ord('q'):
            break
    camCap.release()
    cv.destroyAllWindows()
