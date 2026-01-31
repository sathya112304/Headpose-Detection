import cv2
import mediapipe as mp
import numpy as np
import time
import win32com.client

speaker = win32com.client.Dispatch("SAPI.SpVoice")

def speak(text):
    speaker.Speak(text)

def detect_headpose():
    # Mediapipe Face Mesh
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    model_points = np.array([
        (0.0, 0.0, 0.0),
        (0.0, -63.6, -12.5),
        (-43.3, 32.7, -26.0),
        (43.3, 32.7, -26.0),
        (-28.9, -28.9, -24.1),
        (28.9, -28.9, -24.1)
    ], dtype=np.float64)

    prev_action = None
    last_action_time = 0
    action_cooldown = 0.3

    cap = cv2.VideoCapture(0)

    def classify_pose(yaw, pitch):
        if pitch > 15: return "Looking Down"
        elif pitch < -15: return "Looking Up"
        elif yaw < -15: return "Turned Left"
        elif yaw > 15: return "Turned Right"
        else: return "Looking Straight"

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        img_h, img_w = frame.shape[:2]
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        frame = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2BGR)

        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0].landmark
            image_points = np.array([
                (landmarks[1].x * img_w, landmarks[1].y * img_h),
                (landmarks[152].x * img_w, landmarks[152].y * img_h),
                (landmarks[263].x * img_w, landmarks[263].y * img_h),
                (landmarks[33].x * img_w, landmarks[33].y * img_h),
                (landmarks[287].x * img_w, landmarks[287].y * img_h),
                (landmarks[57].x * img_w, landmarks[57].y * img_h)
            ], dtype=np.float64)

            focal_length = img_w
            center = (img_w / 2, img_h / 2)
            camera_matrix = np.array([[focal_length,0,center[0]],
                                      [0,focal_length,center[1]],
                                      [0,0,1]], dtype="double")
            dist_coeffs = np.zeros((4,1))

            success, rotation_vector, translation_vector = cv2.solvePnP(
                model_points, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
            )

            if success:
                rmat, _ = cv2.Rodrigues(rotation_vector)
                proj_matrix = np.hstack((rmat, translation_vector))
                euler_angles = cv2.decomposeProjectionMatrix(proj_matrix)[6]
                pitch, yaw, roll = [float(angle) for angle in euler_angles]

                action = classify_pose(yaw, pitch)

                current_time = time.time()
                if action != prev_action and (current_time - last_action_time) > action_cooldown:
                    speak(action)
                    prev_action = action
                    last_action_time = current_time

                cv2.putText(frame, f"{action}", (20,30), cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,255,0),2)
                cv2.putText(frame, f"Pitch:{int(pitch)} Yaw:{int(yaw)}", (20,60), cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2)

        cv2.imshow("Head Pose Detection", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
