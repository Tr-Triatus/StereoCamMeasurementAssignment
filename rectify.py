import cv2
import numpy as np

data = np.load("stereo_calibration.npz")

camera_matrix_left = data["camera_matrix_left"]
distortion_left = data["dist_left"]

camera_matrix_right = data["camera_matrix_right"]
distortion_right = data["dist_right"]

R = data["R"]
T = data["T"]
baseline = np.linalg.norm(T)

image_size = tuple(data["image_size"])

print("Calibration image size:", image_size)
print("Baseline:", baseline, "mm")

R1, R2, P1, P2, Q, roi1, roi2 = cv2.stereoRectify(
    camera_matrix_left,
    distortion_left,
    camera_matrix_right,
    distortion_right,
    image_size,
    R,
    T,
    alpha=0
)

print("\nRectification successful!")
print("Left Rectification Matrix:")
print(R1)

print("\nRight Rectification Matrix:")
print(R2)

map1_left, map2_left = cv2.initUndistortRectifyMap(
    camera_matrix_left,
    distortion_left,
    R1,
    P1,
    image_size,
    cv2.CV_32FC1
)

map1_right, map2_right = cv2.initUndistortRectifyMap(
    camera_matrix_right,
    distortion_right,
    R2,
    P2,
    image_size,
    cv2.CV_32FC1
)

print("\nRectification maps generated successfully!")

stereo = cv2.StereoBM_create(
    numDisparities=192,
    blockSize=15
)
stereo.setUniquenessRatio(10)

cap_left = cv2.VideoCapture("left.mp4")
cap_right = cv2.VideoCapture("right.mp4")

if not cap_left.isOpened() or not cap_right.isOpened():
    print("Error: Could not open video files.")
    cap_left.release()
    cap_right.release()
    exit()

left_frames = int(cap_left.get(cv2.CAP_PROP_FRAME_COUNT))
right_frames = int(cap_right.get(cv2.CAP_PROP_FRAME_COUNT))

left_fps = cap_left.get(cv2.CAP_PROP_FPS)
right_fps = cap_right.get(cv2.CAP_PROP_FPS)

print("\n--- Video Information ---")
print("Left video frames:", left_frames)
print("Right video frames:", right_frames)
print("Left video FPS:", left_fps)
print("Right video FPS:", right_fps)

roi = None
checked = False
measurement_done = False
subject_name = "Subject"

while True:
    ret_left, frame_left = cap_left.read()
    ret_right, frame_right = cap_right.read()
    if not ret_left or not ret_right:
        print("End of video or failed to read frames.")
        break

    rectified_left = cv2.remap(frame_left, map1_left, map2_left, cv2.INTER_LINEAR)
    rectified_right = cv2.remap(frame_right, map1_right, map2_right, cv2.INTER_LINEAR)

    gray_left = cv2.cvtColor(rectified_left, cv2.COLOR_BGR2GRAY)
    gray_right = cv2.cvtColor(rectified_right, cv2.COLOR_BGR2GRAY)

    disparity = stereo.compute(gray_left, gray_right)

    valid_pixels = disparity > 0
    valid_percentage = (np.count_nonzero(valid_pixels) / valid_pixels.size) * 100

    if not checked:
        print("Valid disparity pixels:", round(valid_percentage, 2), "%")
        if np.any(valid_pixels):
            print("Minimum disparity:", disparity[valid_pixels].min() / 16)
            print("Maximum disparity:", disparity[valid_pixels].max() / 16)
        else:
            print("No positive disparity values found.")
        checked = True

    disparity_float = disparity.astype(np.float32) / 16.0

    if roi is not None and not measurement_done:
        x, y, w, h = roi
        if w > 0 and h > 0:
            object_width_pixels = w
            object_height_pixels = h

            roi_disparity = disparity_float[y:y+h, x:x+w]
            roi_valid = roi_disparity > 0

            if np.any(roi_valid):
                median_roi = np.median(roi_disparity[roi_valid])
                distance = (camera_matrix_left[0, 0] * baseline / median_roi)
                width_cm = (object_width_pixels * distance / camera_matrix_left[0, 0] / 10)
                height_cm = (object_height_pixels * distance / camera_matrix_left[0, 0] / 10)

                print(f"\n--- {subject_name} Measurements ---")
                print("ROI median disparity:", round(median_roi, 2), "px")
                print("Estimated distance:", round(distance / 10, 2), "cm")
                print("Estimated width:", round(width_cm, 2), "cm")
                print("Estimated height:", round(height_cm, 2), "cm")

                measurement_done = True

            else:
                print("No valid disparity values inside the selected ROI.")

    disparity_display = np.zeros_like(disparity_float)
    disparity_display[valid_pixels] = (disparity_float[valid_pixels] / 192 * 255)
    disparity_display = np.clip(disparity_display, 0, 255).astype(np.uint8)

    if roi is not None:
        x, y, w, h = roi
        cv2.rectangle(
            disparity_display,
            (x, y),
            (x + w, y + h),
            255,
            2
        )

    for y in range(0, 480, 40):
        cv2.line(rectified_left, (0, y), (640, y), (0, 255, 0), 1)
        cv2.line(rectified_right, (0, y), (640, y), (0, 255, 0), 1)

    cv2.imshow("Rectified Left Camera", rectified_left)
    cv2.imshow("Rectified Right Camera", rectified_right)
    cv2.imshow("Disparity Map", disparity_display)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):
        print("\nSelect what you want to measure:")
        print("1 - Person")
        print("2 - Object")

        choice = input("Enter choice: ")

        if choice == "1":
            subject_name = "Person"
        elif choice == "2":
            subject_name = "Object"
        else:
            print("Invalid choice.")
            continue

        roi = cv2.selectROI(
            "Select " + subject_name,
            rectified_left,
            False
        )

        cv2.destroyWindow("Select " + subject_name)
        measurement_done = False

    if key == ord('q'):
        break

cap_left.release()
cap_right.release()
cv2.destroyAllWindows()
