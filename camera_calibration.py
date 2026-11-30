import cv2
import numpy as np

def get_camera_matrix():
    fx = 1280.0
    fy = 1280.0
    cx = 960.0
    cy = 540.0

    camera_matrix = np.array([
        [fx, 0, cx],
        [0, fy, cy],
        [0, 0, 1]
    ], dtype=np.float64)

    return camera_matrix


def get_camera_position():
    return np.array([
        38.5,
        -2.0,
        5.0
    ], dtype=np.float64)
def estimate_camera_pose(image_points):
    object_points = np.array([
        [13.5, 21.0, 0.0],
        [22.5, 21.0, 0.0],
        [22.5, 39.0, 0.0],
        [13.5, 39.0, 0.0]
    ], dtype=np.float32)

    image_points = np.array(image_points, dtype=np.float32)

    success, rvec, tvec = cv2.solvePnP(
        object_points,
        image_points,
        get_camera_matrix(),
        np.zeros((5, 1)),
        flags=cv2.SOLVEPNP_ITERATIVE
    )

    if not success:
        raise RuntimeError("Camera pose estimation failed.")

    rotation_matrix, _ = cv2.Rodrigues(rvec)
    camera_position = -rotation_matrix.T @ tvec

    print("\nCamera position estimated by solvePnP:")
    print(camera_position.flatten())
    return rotation_matrix, tvec

if __name__ == "__main__":
    from court_calibration import calibrate_court

    video_path = "serve_video.mp4"

    result = calibrate_court(video_path)

    if result is None:
        print("Court calibration failed.")
    else:
        matrix, image_points = result

        rotation, translation = estimate_camera_pose(image_points)

        print("\nCamera rotation matrix:")
        print(rotation)

        print("\nCamera translation vector:")
        print(translation)