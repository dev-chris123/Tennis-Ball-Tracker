# Tennis Ball Tracker — Beta 1.0

A Python-based tennis ball tracking project using computer vision. The program detects and tracks a manually selected yellow tennis ball across video frames, records its trajectory, exports tracking data to CSV, and visualizes its movement.

## Features

- **Manual ball selection:** Select the approximate ball location in the video to initialize tracking.
- **Color-based detection:** Uses HSV color segmentation to identify yellow tennis ball candidates.
- **Motion detection:** Compares consecutive frames to distinguish moving objects from stationary background objects.
- **Contour filtering:** Filters candidates using area, aspect ratio, and circularity.
- **Frame-by-frame tracking:** Tracks the selected ball across consecutive frames using its previous position.
- **Automatic stopping:** Ends tracking when the ball is no longer detected.
- **CSV export:** Saves frame numbers, pixel coordinates, and timestamps.
- **Trajectory visualization:** Plots the recorded ball movement.

## Requirements

- Python 3
- OpenCV
- NumPy
- Matplotlib

Install the dependencies:

```bash
pip install opencv-python numpy matplotlib
```

## Project Structure

```text
Tennis-Ball-Tracker/
│
├── ball_tracker.py
├── plot_trajectory.py
├── serve_video.mp4
├── trajectory.csv
└── README.md
```

Your project may contain additional supporting Python files.

## How to Run

### 1. Prepare your video

Place your tennis video in the project directory.

Update the video filename in `ball_tracker.py`:

```python
video_path = "serve_video.mp