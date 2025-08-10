import cv2
from cvzone.HandTrackingModule import HandDetector
from time import sleep
import numpy as np
import cvzone
from pynput.keyboard import Controller

cap = cv2.VideoCapture(0)   #opens default camera
cap.set(3, 1280)
cap.set(4, 720)

detector = HandDetector(detectionCon=0.8)
keys = [["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
        ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/", "@"],
        ["Space", "CapsLock", "<--"]]  # Space, CapsLock, and Backspace keys

finalText = ""
keyboard = Controller()
capsLock = False  # Flag for CapsLock state


def drawAll(img, buttonList):
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        
        # Check if the button is CapsLock and adjust color
        if button.text == "CapsLock":
            # Change color if CapsLock is active
            color = (0, 255, 0) if capsLock else (255, 0, 255)
        else:
            color = (255, 0, 255)

        cvzone.cornerRect(img, (button.pos[0], button.pos[1], button.size[0], button.size[1]), 20, rt=0)
        cv2.rectangle(img, button.pos, (x + w, y + h), color, cv2.FILLED)
        cv2.putText(img, button.text, (x + 20, y + 65), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
    
    return img


class Button():
    def __init__(self, pos, text, size=[85, 85]):
        self.pos = pos
        self.size = size
        self.text = text


buttonList = []
# Create buttons for the keys
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):
        if key == "Space":
            # Position the Space button across the bottom, wide size
            buttonList.append(Button([50, 450], key, size=[500, 85]))
        elif key == "<--":
            # Position the Backspace button to the right of the Space button
            buttonList.append(Button([950, 450], key, size=[200, 85]))
        elif key == "CapsLock":
            # Position the CapsLock button
            buttonList.append(Button([600, 450], key, size=[325, 85]))
        else:
            # Regular buttons
            buttonList.append(Button([100 * j + 50, 100 * i + 50], key))


while True:
    success, img = cap.read()
    hands, img = detector.findHands(img)
    img = drawAll(img, buttonList)

    if hands:
        lmList = hands[0]['lmList']
        for button in buttonList:
            x, y = button.pos
            w, h = button.size

            if x < lmList[8][0] < x + w and y < lmList[8][1] < y + h:
                cv2.rectangle(img, (x - 5, y - 5), (x + w + 5, y + h + 5), (175, 0, 175), cv2.FILLED)
                cv2.putText(img, button.text, (x + 20, y + 65), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                index_finger_tip = (lmList[8][0], lmList[8][1])
                middle_finger_tip = (lmList[12][0], lmList[12][1])
                l, _, _ = detector.findDistance(index_finger_tip, middle_finger_tip)
                print(l)

                ## when clicked
                if l < 40:
                    if button.text == "<--" and finalText:
                        finalText = finalText[:-1]
                        keyboard.press('\b')  # Simulate a backspace press
                    elif button.text == "Space":
                        finalText += " "
                        keyboard.press(' ')
                    elif button.text == "CapsLock":
                        capsLock = not capsLock  # Toggle CapsLock state
                    else:
                        # Adjust text based on CapsLock state
                        if capsLock:
                            finalText += button.text.upper()
                            keyboard.press(button.text.upper())
                        else:
                            finalText += button.text.lower()
                            keyboard.press(button.text.lower())
                    
                    cv2.rectangle(img, button.pos, (x + w, y + h), (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, button.text, (x + 20, y + 65), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                    sleep(0.3)

    # Display the typed text
    cv2.rectangle(img, (50, 550), (900, 650), (175, 0, 175), cv2.FILLED)
    cv2.putText(img, finalText, (60, 630), cv2.FONT_HERSHEY_PLAIN, 5, (255, 255, 255), 5)

    cv2.imshow("Image", img)
    cv2.waitKey(1)