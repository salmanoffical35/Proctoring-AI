import base64
from dataclasses import dataclass
from typing import List
import cv2
import numpy as np
import mediapipe as mp

mp_face = mp.solutions.face_detection.FaceDetection(min_detection_confidence=0.5)
mp_mesh = mp.solutions.face_mesh.FaceMesh(max_num_faces=2, refine_landmarks=True)


@dataclass
class DetectionResult:
    risk_delta: float
    alerts: List[dict]


def _decode_image(data_url: str):
    encoded = data_url.split(",")[-1]
    img_data = base64.b64decode(encoded)
    np_arr = np.frombuffer(img_data, np.uint8)
    return cv2.imdecode(np_arr, cv2.IMREAD_COLOR)


def analyze_frame(frame_b64: str) -> DetectionResult:
    frame = _decode_image(frame_b64)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    alerts = []
    risk_delta = 0.0

    face_res = mp_face.process(rgb)
    count = len(face_res.detections) if face_res.detections else 0

    if count == 0:
        alerts.append({"type": "NO_FACE", "confidence": 0.95, "details": "No face visible"})
        risk_delta += 0.2
    elif count > 1:
        alerts.append({"type": "MULTIPLE_FACES", "confidence": 0.93, "details": f"Detected {count} faces"})
        risk_delta += 0.35

    mesh_res = mp_mesh.process(rgb)
    if mesh_res.multi_face_landmarks:
        landmarks = mesh_res.multi_face_landmarks[0].landmark
        left_eye = landmarks[33]
        right_eye = landmarks[263]
        nose = landmarks[1]
        center_x = (left_eye.x + right_eye.x) / 2
        yaw = abs(nose.x - center_x)
        if yaw > 0.08:
            alerts.append({"type": "LOOKING_AWAY", "confidence": min(0.99, yaw * 7), "details": f"Head yaw {yaw:.3f}"})
            risk_delta += 0.18

        top = landmarks[10].y
        bottom = landmarks[152].y
        movement = abs(bottom - top)
        if movement < 0.25:
            alerts.append({"type": "SUSPICIOUS_POSTURE", "confidence": 0.7, "details": "Face posture unusually low-motion"})
            risk_delta += 0.08

    return DetectionResult(risk_delta=min(risk_delta, 1.0), alerts=alerts)
