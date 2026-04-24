import cv2
from cvzone.HandTrackingModule import HandDetector
import time
import math
import numpy as np
import cvzone

# Setup Camera
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# User Requested: Use cvzone directly
detector = HandDetector(detectionCon=0.8, maxHands=1)

# Keyboard Keys
keys = [["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"]]

finalText = ""

def drawAll(img, buttonList):
    # Modern UI: Semi-transparent background
    imgNew = np.zeros_like(img, np.uint8)
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        cvzone.cornerRect(img, (button.pos[0], button.pos[1], button.size[0], button.size[1]),
                          20, rt=0, colorC=(255, 255, 255)) # Styled corners
        
        cv2.rectangle(imgNew, button.pos, (x + w, y + h), (255, 0, 255), cv2.FILLED)
        cv2.putText(imgNew, button.text, (x + 25, y + 65),
                    cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

    out = img.copy()
    alpha = 0.3
    mask = imgNew.astype(bool)
    out[mask] = cv2.addWeighted(img, alpha, imgNew, 1 - alpha, 0)[mask]
    
    # Put text back on top (since transparency fades it)
    for button in buttonList:
        x, y = button.pos
        cv2.putText(out, button.text, (x + 25, y + 65),
                    cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                    
    return out

class Button():
    def __init__(self, pos, text, size=[85, 85]):
        self.pos = pos
        self.size = size
        self.text = text

buttonList = []
# Create standard QWERTY layout
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):
        buttonList.append(Button([100 * j + 50, 100 * i + 50], key))

# Smoothing Variables
plocX, plocY = 0, 0
clocX, clocY = 0, 0
smoothening = 5 # Higher = smoother but more lag

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1)
    
    # cvzone: findHands returns (hands, img)
    hands, img = detector.findHands(img)
    
    # Draw button UI
    img = drawAll(img, buttonList)

    if hands:
        # Get the first hand
        hand = hands[0]
        lmList = hand["lmList"] # List of 21 Landmark points [x, y, z]
        
        if len(lmList) > 8:
            # Raw Coordinates
            x1, y1 = lmList[8][0], lmList[8][1] # Index
            x2, y2 = lmList[12][0], lmList[12][1] # Middle

            # Smoothing Logic
            clocX = plocX + (x1 - plocX) / smoothening
            clocY = plocY + (y1 - plocY) / smoothening
            
            # Use Integers for Drawing
            cursor_x, cursor_y = int(clocX), int(clocY)
            
            # Draw Visual Cursor (The "Mouse")
            cv2.circle(img, (cursor_x, cursor_y), 15, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (cursor_x, cursor_y), 20, (255, 255, 255), 2)
            
            # Update previous location
            plocX, plocY = clocX, clocY

            for button in buttonList:
                bx, by = button.pos
                bw, bh = button.size

                # Hover Check using SMOOTHED coordinates
                if bx < cursor_x < bx + bw and by < cursor_y < by + bh:
                    # Hover Visual
                    cv2.rectangle(img, (bx - 5, by - 5), (bx + bw + 5, by + bh + 5), (175, 0, 175), cv2.FILLED)
                    cv2.putText(img, button.text, (bx + 20, by + 65),
                                cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                    
                    # Click Logic: Distance between Index Tip (8) and Middle Tip (12)
                    # We calculate manually to avoid cvzone version conflicts
                    length = math.hypot(x2 - x1, y2 - y1)
                    
                    # Visualise Click Distance
                    # Draw line between fingers
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    cv2.line(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
                    cv2.circle(img, (cx, cy), 5, (255, 0, 0), cv2.FILLED)

                    # If fingers are close (Click)
                    if length < 35:
                        cv2.rectangle(img, button.pos, (bx + bw, by + bh), (0, 255, 0), cv2.FILLED)
                        cv2.putText(img, button.text, (bx + 20, by + 65),
                                    cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                        
                        # Click Visual
                        cv2.circle(img, (cx, cy), 10, (0, 255, 0), cv2.FILLED)
                        
                        finalText += button.text
                        time.sleep(0.15) # Debounce 
 

    # Text Box
    cv2.rectangle(img, (50, 350), (1000, 450), (175, 0, 175), cv2.FILLED)
    cv2.putText(img, finalText, (60, 430),
                cv2.FONT_HERSHEY_PLAIN, 5, (255, 255, 255), 5)

    cv2.imshow("Powerful AI Keyboard", img)
    
    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
