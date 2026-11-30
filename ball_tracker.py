
import math
import cv2
import numpy as np
import os
from court_calibration import calibrate_court, transform_point
print("BALL TRACKER STARTED")
clicked_point = None

DISPLAY_WIDTH = 960
DISPLAY_HEIGHT = 540

def select_ball(event, x, y, flags, param):
    global clicked_point

    if event == cv2.EVENT_LBUTTONDOWN and clicked_point is None:
        clicked_point = (
            int(x * 1920 / DISPLAY_WIDTH),
            int(y * 1080 / DISPLAY_HEIGHT)
        )
        print("Selected video coordinates:", clicked_point)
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
        x, y, w, h = cv2.boundingRect(contour)
        aspect_ratio = w / max(h, 1)

        print(
            "Contour:",
            "area =", area,
            "aspect ratio =", round(aspect_ratio, 2),
            "center =", (x + w // 2, y + h // 2)
        )

        if not (30 < area < 1500):
            continue

        x, y, w, h = cv2.boundingRect(contour)

        # Reject extremely elongated shapes
        aspect_ratio = w / max(h, 1)

        if not (0.4 < aspect_ratio < 4.0):
            continue

        # Measure how circular the contour is
        perimeter = cv2.arcLength(contour, True)

        if perimeter == 0:
            continue

        circularity = (
            4 * np.pi * area / (perimeter ** 2)
        )

        print("Circularity:", round(circularity, 3))

        if circularity < 0.15:
            continue

        filtered_contours.append(contour)


    # Debug windows
    cv2.imshow("Yellow Mask", yellow_mask)
    cv2.imshow("Movement Mask", movement_mask)
    cv2.imshow("Combined Mask", combined_mask)

    return filtered_contours, combined_mask
def calculate_pixel_speed(position1, position2, frame_difference, fps):
    distance = math.dist(position1, position2)
    elapsed_time = frame_difference / fps

    if elapsed_time <= 0:
        return 0

    return distance / elapsed_time
def show_frame(capture, frame_number):
    # Save the current video position
    current_position = capture.get(cv2.CAP_PROP_POS_FRAMES)

    # Jump to the requested frame
    capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)

    ret, frame = capture.read()

    if ret:
        print("Displaying frame:", frame_number)
        cv2.imshow("Exact Frame", frame)
        cv2.waitKey(0)
        cv2.destroyWindow("Exact Frame")
    else:
        print("Could not read frame:", frame_number)

    # Restore the original video position
    capture.set(cv2.CAP_PROP_POS_FRAMES, current_position)
def pause_video():
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        return False

    if key == ord(' '):
        print("PAUSED — Press SPACE to resume or Q to quit")

        while True:
            key = cv2.waitKey(0) & 0xFF

            if key == ord(' '):
                print("RESUMED")
                break

            if key == ord('q'):
                return False

    return True
video_path = "serve_video.mp4"
start_frame = 150  # Temporary example; replace with serve-contact frame
calibration = calibrate_court(video_path)

if calibration is None:
    print("Court calibration failed.")
    exit()

matrix, image_points = calibration
capture = cv2.VideoCapture(video_path)

fps = capture.get(cv2.CAP_PROP_FPS)
print("Video FPS:", fps)
show_frame(capture, 160)
capture.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

ret, previous_frame = capture.read()
if not ret:
    print("ERROR: Could not read first frame.")
    capture.release()
    exit()
previous_ball_center = None
trajectory = []
cv2.namedWindow("Ball Tracking")
cv2.setMouseCallback("Ball Tracking", select_ball)
while capture.isOpened():
    ret, frame = capture.read()

    if not ret:
        break
    frame_number = int(capture.get(cv2.CAP_PROP_POS_FRAMES)) - 1
    contours, mask = detect_ball(frame, previous_frame)

    output = frame.copy()
    candidates = []

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        center = (x + w // 2, y + h // 2)
        candidates.append((center, contour))

    selected = None
    MAX_JUMP = 400  # Maximum movement in pixels per frame

    if candidates:
        if previous_ball_center is None and clicked_point is not None:
            closest = min(
                candidates,
                key=lambda item: math.dist(item[0], clicked_point)
            )

            if math.dist(closest[0], clicked_point) < 150:
                selected = closest

        elif previous_ball_center is not None:
            closest = min(
                candidates,
                key=lambda item: math.dist(item[0], previous_ball_center)
            )

            distance = math.dist(closest[0], previous_ball_center)

            if distance <= MAX_JUMP:
                selected = closest
    print("Candidates:", len(candidates),
          "| Selected:", selected is not None)
    if selected is not None:
        center, contour = selected

        print(
            "Frame:", frame_number,
            "| Pixel position:", center
        )
        x, y, w, h = cv2.boundingRect(contour)

        cv2.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.circle(output, center, 4, (0, 0, 255), -1)

        previous_ball_center = center
        trajectory.append((frame_number, center))

    if clicked_point is not None:
        cv2.circle(output, clicked_point, 8, (0, 255, 255), 2)
    display_frame = cv2.resize(
        output,
        (DISPLAY_WIDTH, DISPLAY_HEIGHT)
    )

    cv2.imshow("Ball Tracking", display_frame)

    previous_frame = frame.copy()

    if not pause_video():
        break
capture.release()

if len(trajectory) >= 2:
    total_distance = 0

    for i in range(1, len(trajectory)):
        previous_frame, previous_center = trajectory[i - 1]
        current_frame, current_center = trajectory[i]

        frame_difference = current_frame - previous_frame

        distance = math.dist(previous_center, current_center)
        total_distance += distance

        speed = calculate_pixel_speed(
            previous_center,
            current_center,
            frame_difference,
            fps
        )

        print(
            f"Frames {previous_frame}-{current_frame}: "
            f"{speed:.2f} pixels/second"
        )

    first_frame = trajectory[0][0]
    last_frame = trajectory[-1][0]

    elapsed_time = (last_frame - first_frame) / fps

    average_speed = total_distance / elapsed_time

    print("\n--- FINAL RESULTS ---")
    print("Total pixel distance:", total_distance)
    print("Elapsed time:", elapsed_time)
    print("Average pixel speed:", average_speed, "pixels/second")

cv2.destroyAllWindows()