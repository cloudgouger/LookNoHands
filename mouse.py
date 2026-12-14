import pyautogui
import socket
from pynput.mouse import Button, Controller
from pynput.keyboard import Key
import time
import threading
import json
W, H = pyautogui.size()
print(pyautogui.size())

mouse = Controller()
kb = Controller()


def networkListener():
    previousX = None
    previousY = None
    alpha = 0.4
    lastTime = 0.0
    mouseState = False

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as recieverSocket:
        recieverSocket.bind(('127.0.0.1', 8000))
        while True:
            time.sleep(0.0000001)
            data = recieverSocket.recv(1024)
            dumped = json.loads(data.decode())
            if dumped['type'] == "Left":
                if dumped['pinch'] == True:
                    #mouseState = True 
                    mouse.click(Button.left)
                    lastTime = time.time()
                    print("pinch")
                #elif dumped['pinch'] == False and mouseState == True and time.time() - lastTime > 0.5:
                #    print("release")
                #    mouseState = False
                #    mouse.release(Button.left)
                #    lastTime = time.time()
                #else: print(time.time() - lastTime)

                #elif dumped['pinch'] == False and mouseState == True:
                #    mouseState = False
                #    mouse.release(Button.left)
                if dumped['trigger'] == True:
                    mouse.scroll(0, -1)
                if previousX == None and previousY == None:
                    finalX = float(dumped['x']) * W
                    finalY = float(dumped['y']) * H 
                    previousX = float(dumped['x'])
                    previousY = float(dumped['y'])
                    continue
                else:
                    cleanedX = alpha * float(dumped['x']) + (1-alpha) * previousX
                    cleanedY = alpha * float(dumped['y']) + (1-alpha) * previousY
                    previousX = cleanedX
                    previousY = cleanedY
                    scaledX = cleanedX * W
                    scaledY = cleanedY * H 
                    #finalX = float(dumped['x']) * W
                    #finalY = float(dumped['y']) * H
                    #print(scaledX, scaledY) 
                    mouse.position = (scaledX, scaledY)
            if dumped['type'] == "Right":
                if dumped['trigger'] == True:
                    mouse.scroll(0, 1)
                    time.sleep(0.0000001)
                #elif dumped['trigger'] == False:
                    #mouse.scroll(0, 1)
                #elif dumped['pinch'] == True:
                    #kb.tap(Key.media_play_pause)




            #pyautogui.moveTo(finalX, finalY)

networkThread = threading.Thread(target=networkListener(), name="networkThread", daemon=True)
networkThread.start()


