import cv2
import mediapipe as mp
import time
import argparse

from pathlib import Path
from .camera import Camera


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    PROJECT_ROOT
    / "assets"
    / "models"
    / "hand_landmarker.task"
)

INDEX_FINGERTIP = 8

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


# ==========================================
# 2. HAND TRACKER CLASS
# ==========================================

class HandTracker:

    def __init__(self, model_path=MODEL_PATH):

        if not Path(model_path).is_file():

            raise FileNotFoundError(
                f"Model not found: {model_path}"
            )

        options = mp.tasks.vision.HandLandmarkerOptions(

            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            ),

            running_mode=mp.tasks.vision.RunningMode.VIDEO,

            num_hands=1,

            min_hand_detection_confidence=0.5,

            min_hand_presence_confidence=0.5,

            min_tracking_confidence=0.5
        )

        self.landmarker = (
            mp.tasks.vision.HandLandmarker
            .create_from_options(options)
        )

        self.last_timestamp = -1

    # ======================================
    # 3. DETECT HAND LANDMARKS
    # ======================================

    def detect(self, frame):

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        timestamp = int(
            time.monotonic() * 1000
        )

        timestamp = max(
            timestamp,
            self.last_timestamp + 1
        )

        self.last_timestamp = timestamp

        result = self.landmarker.detect_for_video(
            mp_image,
            timestamp
        )

        if not result.hand_landmarks:
            return None

        return result.hand_landmarks[0]

    # ======================================
    # 4. EXTRACT FINGERTIP COORDINATES
    # ======================================

    def get_fingertip(self, landmarks, frame):

        if landmarks is None:
            return None

        height, width = frame.shape[:2]

        fingertip = landmarks[INDEX_FINGERTIP]

        x = int(fingertip.x * width)
        y = int(fingertip.y * height)

        if not (0 <= x < width and 0 <= y < height):
            return None

        return x, y

    # ======================================
    # 5. DRAW HAND LANDMARKS
    # ======================================

    def draw_landmarks(self, frame, landmarks):

        if landmarks is None:
            return frame

        height, width = frame.shape[:2]

        points = []

        for landmark in landmarks:

            x = int(landmark.x * width)
            y = int(landmark.y * height)

            points.append((x, y))

        # Draw hand skeleton
        for start, end in HAND_CONNECTIONS:

            cv2.line(
                frame,
                points[start],
                points[end],
                (255, 180, 0),
                2
            )

        # Draw individual landmarks
        for index, point in enumerate(points):

            cv2.circle(
                frame,
                point,
                4,
                (0, 0, 255),
                -1
            )

            cv2.putText(
                frame,
                str(index),
                (point[0] + 5, point[1] - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (255, 255, 255),
                1
            )

        # Highlight index fingertip
        fingertip = self.get_fingertip(
            landmarks,
            frame
        )

        if fingertip is not None:

            cv2.circle(
                frame,
                fingertip,
                9,
                (0, 255, 0),
                -1
            )

            cv2.circle(
                frame,
                fingertip,
                12,
                (255, 255, 255),
                2
            )

        return frame

    # ======================================
    # 6. RELEASE MODEL RESOURCES
    # ======================================

    def close(self):

        self.landmarker.close()


# ==========================================
# 7. INDEPENDENT TRACKING TEST
# ==========================================

def test_hand_tracking(camera_index=1):

    camera = Camera(camera_index=camera_index)

    tracker = None

    frame_count = 0
    detected_count = 0
    processing_total = 0.0

    measured_fps = 0.0
    average_processing_ms = 0.0
    detection_rate = 0.0

    try:

        camera.start()

        tracker = HandTracker()

        start_time = time.perf_counter()

        while True:

            frame = camera.read()

            if frame is None:

                print("Failed to capture frame.")
                break

            # Measure hand detection processing
            detection_start = time.perf_counter()

            landmarks = tracker.detect(frame)

            detection_end = time.perf_counter()

            processing_ms = (
                detection_end - detection_start
            ) * 1000

            processing_total += processing_ms

            frame_count += 1

            # Extract fingertip
            fingertip = tracker.get_fingertip(
                landmarks,
                frame
            )

            # Draw detected landmarks
            if landmarks is not None:

                detected_count += 1

                tracker.draw_landmarks(
                    frame,
                    landmarks
                )

            # Update performance metrics
            current_time = time.perf_counter()

            elapsed = current_time - start_time

            if elapsed >= 1.0:

                measured_fps = frame_count / elapsed

                average_processing_ms = (
                    processing_total / frame_count
                )

                detection_rate = (
                    detected_count / frame_count
                ) * 100

                frame_count = 0
                detected_count = 0
                processing_total = 0.0

                start_time = current_time

            # Status information
            if fingertip is not None:

                status = f"Fingertip: {fingertip}"

            else:

                status = "Fingertip not detected"

            metrics = [
                f"FPS: {measured_fps:.1f}",
                f"Detection: {average_processing_ms:.1f} ms",
                f"Hand detected: {detection_rate:.1f}%",
                status
            ]

            for index, text in enumerate(metrics):

                cv2.putText(
                    frame,
                    text,
                    (20, 35 + index * 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            cv2.imshow(
                "Hand Tracking - Press Q to Exit",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break

    finally:

        if tracker is not None:
            tracker.close()

        camera.stop()

        cv2.destroyAllWindows()


# ==========================================
# 8. ENTRY POINT
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--camera",
        type=int,
        default=1
    )

    args = parser.parse_args()

    test_hand_tracking(args.camera)
