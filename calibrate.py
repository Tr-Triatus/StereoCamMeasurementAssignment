import cv2
import numpy as np

CHESSBOARD_SIZE = (9, 6)
SQUARE_SIZE = 25.0
TOTAL_IMAGES = 35

objp = np.zeros(
    (CHESSBOARD_SIZE[0] * CHESSBOARD_SIZE[1], 3),
    np.float32
)

objp[:, :2] = np.mgrid[
    0:CHESSBOARD_SIZE[0],
    0:CHESSBOARD_SIZE[1]
].T.reshape(-1, 2)

objp *= SQUARE_SIZE

object_points = []
left_image_points = []
right_image_points = []

image_size = None

criteria = (
    cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

for i in range(TOTAL_IMAGES):
    filename = f"{i}.png"
    left_image = cv2.imread(f"calibration_images/left/{filename}")
    right_image = cv2.imread(f"calibration_images/right/{filename}")

    if left_image is None or right_image is None:
        print(f"Image pair {i} could not be loaded.")
        continue

    gray_left = cv2.cvtColor(left_image, cv2.COLOR_BGR2GRAY)
    gray_right = cv2.cvtColor(right_image, cv2.COLOR_BGR2GRAY)

    if gray_left.shape != gray_right.shape:
        print(f"Image pair {i} has different image sizes.")
        continue

    image_size = gray_left.shape[::-1]
    print("Image resolution:", image_size)

    found_left, corners_left = cv2.findChessboardCorners(gray_left, CHESSBOARD_SIZE)
    found_right, corners_right = cv2.findChessboardCorners(gray_right, CHESSBOARD_SIZE)

    if found_left and found_right:
        refined_left = cv2.cornerSubPix(
            gray_left,
            corners_left,
            (11, 11),
            (-1, -1),
            criteria
        )

        refined_right = cv2.cornerSubPix(
            gray_right,
            corners_right,
            (11, 11),
            (-1, -1),
            criteria
        )

        object_points.append(objp.copy())
        left_image_points.append(refined_left)
        right_image_points.append(refined_right)

        print(f"Image pair {i}: Accepted")

    else:
        print(f"Image pair {i}: Chessboard not detected")

if len(object_points) < 10:
    print("Not enough valid image pairs for calibration.")
else:
    print("\nStarting individual camera calibration...")

    rms_left, camera_matrix_left, dist_left, _, _ = (
        cv2.calibrateCamera(
            object_points,
            left_image_points,
            image_size,
            None,
            None
        )
    )

    rms_right, camera_matrix_right, dist_right, _, _ = (
        cv2.calibrateCamera(
            object_points,
            right_image_points,
            image_size,
            None,
            None
        )
    )

    print("\nLeft camera RMS:", rms_left)
    print("Right camera RMS:", rms_right)
    print("\nStarting stereo calibration...")

    stereo_criteria = (
        cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
        100,
        1e-5
    )

    rms_stereo, camera_matrix_left, dist_left, \
    camera_matrix_right, dist_right, R, T, E, F = (
        cv2.stereoCalibrate(
            object_points,
            left_image_points,
            right_image_points,
            camera_matrix_left,
            dist_left,
            camera_matrix_right,
            dist_right,
            image_size,
            criteria=stereo_criteria,
            flags=cv2.CALIB_FIX_INTRINSIC
        )
    )

    baseline = np.linalg.norm(T)

    print("\n========== STEREO CALIBRATION RESULTS ==========")
    print("\nStereo RMS:", rms_stereo)
    print("\nLeft Camera Matrix:")
    print(camera_matrix_left)
    print("\nRight Camera Matrix:")
    print(camera_matrix_right)
    print("\nRotation Matrix:")
    print(R)
    print("\nTranslation Vector (mm):")
    print(T)
    print("\nBaseline (mm):")
    print(baseline)

    np.savez(
        "stereo_calibration.npz",
        camera_matrix_left=camera_matrix_left,
        dist_left=dist_left,
        camera_matrix_right=camera_matrix_right,
        dist_right=dist_right,
        R=R,
        T=T,
        E=E,
        F=F,
        image_size=image_size
    )

    print("\nCalibration data saved successfully!")