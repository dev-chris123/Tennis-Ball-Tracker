import math

width = 1920
height = 1080

horizontal_fov = 2 * math.atan(36 / (2 * 24))
vertical_fov = 2 * math.atan(
    math.tan(horizontal_fov / 2) * height / width
)

fx = width / (2 * math.tan(horizontal_fov / 2))
fy = height / (2 * math.tan(vertical_fov / 2))

print("Horizontal FOV:", math.degrees(horizontal_fov))
print("Vertical FOV:", math.degrees(vertical_fov))
print("Focal length X:", fx, "pixels")
print("Focal length Y:", fy, "pixels")