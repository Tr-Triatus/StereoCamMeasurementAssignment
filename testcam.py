import cv2

left_camera = cv2.VideoCapture(2)
right_camera = cv2.VideoCapture(1)

if not left_camera.isOpened():
    print("Cannot access left camera!")
if not right_camera.isOpened():
    print("Cannot access right camera!")

while left_camera.isOpened() and right_camera.isOpened():
    ret_left, frame_left = left_camera.read()
    ret_right, frame_right = right_camera.read()
    if not ret_left or not ret_right:
        print("Failed to capture frames!")
        break

    cv2.imshow("Left Camera", frame_left)
    cv2.imshow("Right Camera", frame_right)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

left_camera.release()
right_camera.release()

cv2.destroyAllWindows()