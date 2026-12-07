import cv2


LEFT_CAM = 1
RIGHT_CAM = 2

CHESSBOARD_SIZE = (9, 6)

left_camera = cv2.VideoCapture(LEFT_CAM)
right_camera = cv2.VideoCapture(RIGHT_CAM)

WIDTH = 640
HEIGHT = 480

left_camera.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
left_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

right_camera.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
right_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

if not left_camera.isOpened() or not right_camera.isOpened():
    print("Error: Could not open both cameras!")
    left_camera.release()
    right_camera.release()
    exit()

count = 0

print("Press S to capture an image pair.")
print("Press Q to quit.")

while True:
    left_camera.grab()
    right_camera.grab()

    ret_left, frame_left = left_camera.retrieve()
    ret_right, frame_right = right_camera.retrieve()

    if not ret_left or not ret_right:
        print("Camera capture failed!")
        break

    gray_left = cv2.cvtColor(frame_left, cv2.COLOR_BGR2GRAY)
    gray_right = cv2.cvtColor(frame_right, cv2.COLOR_BGR2GRAY)

    found_left, corners_left = cv2.findChessboardCorners(
        gray_left, CHESSBOARD_SIZE
    )

    found_right, corners_right = cv2.findChessboardCorners(
        gray_right, CHESSBOARD_SIZE
    )

    preview_left = frame_left.copy()
    preview_right = frame_right.copy()

    if found_left:
        cv2.drawChessboardCorners(
            preview_left, CHESSBOARD_SIZE, corners_left, found_left
        )

    if found_right:
        cv2.drawChessboardCorners(
            preview_right, CHESSBOARD_SIZE, corners_right, found_right
        )

    cv2.imshow("Left Camera", preview_left)
    cv2.imshow("Right Camera", preview_right)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):
        if found_left and found_right:
            filename = f"{count}.png"
            cv2.imwrite(f"calibration_images/left/{filename}", frame_left)
            cv2.imwrite(f"calibration_images/right/{filename}", frame_right)
            print(f"Captured image pair: {count}")
            count += 1
        else:
            print("Chessboard not detected in both cameras. Try again!")

    elif key == ord('q'):
        break

left_camera.release()
right_camera.release()
cv2.destroyAllWindows()

print(f"Total image pairs captured: {count}")