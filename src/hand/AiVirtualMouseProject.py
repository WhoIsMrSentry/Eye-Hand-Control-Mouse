"""Hand tracking entrypoint in src package."""

import time
import cv2
import numpy as np
try:
    from . import HandTrackingModule as htm
except Exception:
    import HandTrackingModule as htm
try:
    import autopy
except Exception:
    autopy = None


def start(wCam=640, hCam=480, frameR=100, smoothening=7, wanted_cam_indices=None):
    if wanted_cam_indices is None:
        wanted_cam_indices = [1, 0]

    pTime = 0
    plocX, plocY = 0, 0
    clocX, clocY = 0, 0
    dragMode = False

    cap = None
    for idx in wanted_cam_indices:
        cap = cv2.VideoCapture(idx)
        if cap is not None and cap.isOpened():
            break
        else:
            try:
                cap.release()
            except Exception:
                pass
            cap = None

    if cap is None:
        raise RuntimeError("Could not open any camera. Tried indices: {}".format(wanted_cam_indices))

    cap.set(3, wCam)
    cap.set(4, hCam)
    detector = htm.handDetector(maxHands=1)
    if autopy is not None:
        wScr, hScr = autopy.screen.size()
    else:
        wScr, hScr = 1920, 1080

    while True:
        success, img = cap.read()
        if not success or img is None or img.size == 0:
            if cap is None or not cap.isOpened():
                for idx in wanted_cam_indices:
                    cap = cv2.VideoCapture(idx)
                    if cap is not None and cap.isOpened():
                        cap.set(3, wCam)
                        cap.set(4, hCam)
                        break
            time.sleep(0.05)
            continue

        img = detector.findHands(img)
        lmList, bbox = detector.findPosition(img)

        if len(lmList) != 0:
            x1, y1 = lmList[8][1:]
            x2, y2 = lmList[12][1:]

        if len(lmList) != 0:
            fingers = detector.fingersUp()
            cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 255), 2)

            if fingers[0] == 1 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                if autopy is not None:
                    autopy.mouse.click(autopy.mouse.Button.RIGHT)
                cv2.putText(img, "RIGHT CLICK", (50, 100), cv2.FONT_HERSHEY_PLAIN, 2, (0, 0, 255), 2)
                time.sleep(0.3)

            elif fingers[0] == 0 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                if not dragMode:
                    dragMode = True
                    if autopy is not None:
                        autopy.mouse.toggle(down=True)
                x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
                y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))
                clocX = plocX + (x3 - plocX) / smoothening
                clocY = plocY + (y3 - plocY) / smoothening
                if autopy is not None:
                    autopy.mouse.move(wScr - clocX, clocY)
                cv2.putText(img, "DRAG MODE", (50, 100), cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 0), 2)
                cv2.circle(img, (x1, y1), 15, (255, 255, 0), cv2.FILLED)
                plocX, plocY = clocX, clocY

            elif dragMode:
                dragMode = False
                if autopy is not None:
                    autopy.mouse.toggle(down=False)

            elif fingers[1] == 1 and fingers[2] == 0:
                x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
                y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))
                clocX = plocX + (x3 - plocX) / smoothening
                clocY = plocY + (y3 - plocY) / smoothening
                if autopy is not None:
                    autopy.mouse.move(wScr - clocX, clocY)
                cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
                plocX, plocY = clocX, clocY

            elif fingers[1] == 1 and fingers[2] == 1:
                length, img, lineInfo = detector.findDistance(8, 12, img)
                if length < 40:
                    cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)
                    if autopy is not None:
                        autopy.mouse.click()
        else:
            if dragMode:
                dragMode = False
                if autopy is not None:
                    autopy.mouse.toggle(down=False)
            cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 255), 2)

        cTime = time.time()
        fps = 1 / (cTime - pTime) if pTime != 0 else 0
        pTime = cTime
        cv2.putText(img, str(int(fps)), (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
        cv2.imshow("Image", img)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    try:
        cap.release()
    except Exception:
        pass
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start()
