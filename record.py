import cv2

LEFT_CAM = 1
RIGHT_CAM = 2

cap_left = cv2.VideoCapture(LEFT_CAM, cv2.CAP_DSHOW)
cap_right = cv2.VideoCapture(RIGHT_CAM, cv2.CAP_DSHOW)

for cap in (cap_left, cap_right):
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out_left = cv2.VideoWriter("left.mp4", fourcc, 30, (640, 480))
out_right = cv2.VideoWriter("right.mp4", fourcc, 30, (640, 480))

print("Press SPACE to start recording.")
print("Press Q to stop recording.")
recording = False

while True:
    cap_left.grab()
    cap_right.grab()

    ret_left, frame_left = cap_left.retrieve()
    ret_right, frame_right = cap_right.retrieve()

    if not ret_left or not ret_right:
        print("Failed to capture frames.")
        break

    cv2.imshow("Left Camera", frame_left)
    cv2.imshow("Right Camera", frame_right)
    key = cv2.waitKey(1) & 0xFF

    if key == ord(' '):
        recording = True
        print("Recording started!")
    if recording:
        out_left.write(frame_left)
        out_right.write(frame_right)
    if key == ord('q'):
        break

cap_left.release()
cap_right.release()
out_left.release()
out_right.release()
cv2.destroyAllWindows()
print("Recording saved!")
