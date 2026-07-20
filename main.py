
# next version


import cv2
import numpy as np

def nothing(x):
    pass


# -------------------------------
# Webcam Open
# -------------------------------
cap = cv2.VideoCapture(0)

# -------------------------------
# Trackbars Window
# -------------------------------
cv2.namedWindow("Trackbars")

cv2.createTrackbar("Hue Min", "Trackbars", 0, 179, nothing)
cv2.createTrackbar("Hue Max", "Trackbars", 10, 179, nothing)

cv2.createTrackbar("Sat Min", "Trackbars", 120, 255, nothing)
cv2.createTrackbar("Sat Max", "Trackbars", 255, 255, nothing)

cv2.createTrackbar("Val Min", "Trackbars", 70, 255, nothing)
cv2.createTrackbar("Val Max", "Trackbars", 255, 255, nothing)

previous = None

# -------------------------------
# Main Loop
# -------------------------------
while True:

    success, frame = cap.read()

    if not success:
        break

    # BGR → HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Trackbar Values
    hMin = cv2.getTrackbarPos("Hue Min", "Trackbars")
    hMax = cv2.getTrackbarPos("Hue Max", "Trackbars")

    sMin = cv2.getTrackbarPos("Sat Min", "Trackbars")
    sMax = cv2.getTrackbarPos("Sat Max", "Trackbars")

    vMin = cv2.getTrackbarPos("Val Min", "Trackbars")
    vMax = cv2.getTrackbarPos("Val Max", "Trackbars")

    # HSV Range
    lower = np.array([hMin, sMin, vMin])
    upper = np.array([hMax, sMax, vMax])

    # Print only when values change
    current = (hMin, hMax, sMin, sMax, vMin, vMax)

    if current != previous:
        print("Lower :", lower)
        print("Upper :", upper)
        print("--------------------------")
        previous = current

    # Create Mask
    mask = cv2.inRange(hsv, lower, upper)

    # Apply Mask
    result = cv2.bitwise_and(frame, frame, mask=mask)

    # Find Contours
    contours, hierarchy = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    # Loop through contours
    for cnt in contours:

        area = cv2.contourArea(cnt)

        if area > 500:

            x, y, w, h = cv2.boundingRect(cnt)

            # Green Rectangle
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            # Text
            cv2.putText(
                frame,
                "RED",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

    # Show Windows
    cv2.imshow("Original", frame)
    cv2.imshow("Mask", mask)
    cv2.imshow("Result", result)

    # ESC to Exit
    if cv2.waitKey(1) & 0xFF == 27:
        break


cap.release()
cv2.destroyAllWindows()







# code after refactor

import cv2
import numpy as np


def nothing(x):
    pass


# -----------------------------
# Trackbars
# -----------------------------
cv2.namedWindow("Trackbars")

trackbars = [
    ("Hue Min", 0, 179),
    ("Hue Max", 179, 179),
    ("Sat Min", 120, 255),
    ("Sat Max", 255, 255),
    ("Val Min", 70, 255),
    ("Val Max", 255, 255)
]

for name, value, maximum in trackbars:
    cv2.createTrackbar(name, "Trackbars", value, maximum, nothing)


# -----------------------------
# Read Trackbar Values
# -----------------------------
def get_trackbar_values():

    values = {}

    for name, _, _ in trackbars:
        values[name] = cv2.getTrackbarPos(name, "Trackbars")

    return values


# -----------------------------
# Draw Rectangle + Text
# -----------------------------
def draw_detection(frame, contour, color_name, box_color):

    x, y, w, h = cv2.boundingRect(contour)

    cv2.rectangle(
        frame,
        (x, y),
        (x + w, y + h),
        box_color,
        2
    )

    cv2.putText(
        frame,
        color_name,
        (x, y - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        box_color,
        2
    )


# -----------------------------
# Detect Color
# -----------------------------
def detect_color(frame, values):

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    lower = np.array([
        values["Hue Min"],
        values["Sat Min"],
        values["Val Min"]
    ])

    upper = np.array([
        values["Hue Max"],
        values["Sat Max"],
        values["Val Max"]
    ])

    mask = cv2.inRange(hsv, lower, upper)

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    for contour in contours:

        area = cv2.contourArea(contour)

        if area > 500:

            draw_detection(
                frame,
                contour,
                "Detected",
                (0, 255, 0)
            )

    return frame, mask


# -----------------------------
# Webcam
# -----------------------------
cap = cv2.VideoCapture(0)

while True:

    success, frame = cap.read()

    if not success:
        break

    values = get_trackbar_values()

    frame, mask = detect_color(frame, values)

    cv2.imshow("Webcam", frame)
    cv2.imshow("Mask", mask)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()