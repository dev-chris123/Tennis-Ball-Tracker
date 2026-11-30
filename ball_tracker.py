import math
import cv2
import numpy as np
import os

print("BALL TRACKER STARTED")

def detect_ball(frame, previous_frame):
    # Convert current frame to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Tennis ball color threshold
    lower_yellow = np.array([22, 100, 120])
    upper_yellow = np.array([38, 255, 255])

    yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)

    # Detect movement between consecutive frames
    difference = cv2.absdiff(frame, previous_frame)
    gray_difference = cv2.cvtColor(difference, cv2.COLOR_BGR2GRAY)

    _, movement_mask = cv2.threshold(
        gray_difference, 15, 255, cv2.THRESH_BINARY
    )

    # Keep yellow pixels that also changed between frames
    combined_mask = cv2.bitwise_and(yellow_mask, movement_mask)

    # Connect nearby pixels belonging to the same object
    kernel = np.ones((3, 3), np.uint8)
    combined_mask = cv2.morphologyEx(
        combined_mask, cv2.MORPH_CLOSE, kernel
    )

    contours, hierarchy = cv2.findContours(
        combined_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    filtered_contours = []

    for contour in contours:
        area = cv2.contourArea(contour)

        if not (8 < area < 800):
            continue

        x, y, w, h = cv2.boundingRect(contour)

        # Reject extremely elongated shapes
        aspect_ratio = w / max(h, 1)

        if not (0.4 < aspect_ratio < 2.5):
            continue

        # Measure how circular the contour is
        perimeter = cv2.arcLength(contour, True)

        if perimeter == 0:
            continue

        circularity = (
            4 * np.pi * area / (perimeter ** 2)
        )

        if circularity < 0.25:
            continue

        filtered_contours.append(contour)

    # Debug windows
    cv2.imshow("Yellow Mask", yellow_mask)
    cv2.imshow("Movement Mask", movement_mask)
    cv2.imshow("Combined Mask", combined_mask)

    return filtered_contours, combined_mask
video_path = "serve_video.mp4"

capture = cv2.VideoCapture(video_path)

if not capture.isOpened():
    print("ERROR: Could not open video:", video_path)
    exit()

fps = capture.get(cv2.CAP_PROP_FPS)
print("Video FPS:", fps)

ret, previous_frame = capture.read()

if not ret:
    print("ERROR: Could not read first frame.")
    capture.release()
    exit()
previous_ball_center = None
while capture.isOpened():
    ret, frame = capture.read()

    if not ret:
        break

    contours, mask = detect_ball(frame, previous_frame)

    output = frame.copy()

    candidates = []

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        center = (x + w // 2, y + h // 2)
        candidates.append((center, contour))

    selected = None

    if candidates:
        if previous_ball_center is None:
            # Initially choose the largest candidate
            selected = max(
                candidates,
                key=lambda item: cv2.contourArea(item[1])
            )
        else:
            # Choose the candidate closest to the previous position
            selected = min(
                candidates,
                key=lambda item: math.dist(item[0], previous_ball_center)
            )

    if selected is not None:
        center, contour = selected
        x, y, w, h = cv2.boundingRect(contour)

        cv2.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.circle(output, center, 4, (0, 0, 255), -1)

        previous_ball_center = center

    cv2.imshow("Ball Tracking", output)

    previous_frame = frame.copy()

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

capture.release()
cv2.destroyAllWindows()