import cv2
import numpy as np
import pygame
import argparse
import json

from pathlib import Path

from .camera import Camera
from .hand_tracking import HandTracker

from .marker_detection import (
    MarkerDetector,
    create_calibration_screen
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CALIBRATION_PATH = PROJECT_ROOT / "calibration.json"

MARKER_IDS = [0, 1, 2, 3]

REQUIRED_FRAMES = 10

RANSAC_THRESHOLD = 5.0

MAX_RMSE = 5.0

MIN_INLIERS = 12

WHITE = (255, 255, 255)
GREEN = (22, 163, 74)
GREY = (180, 180, 180)
DARK_BLUE = (23, 52, 83)


# ==========================================
# 2. CALIBRATION CLASS
# ==========================================

class Calibration:

    def __init__(self):

        self.matrix = None
        self.rmse = None
        self.inlier_count = 0

    # Calculate the homography matrix
    def calculate(self, camera_markers, projector_points):

        self.matrix = None
        self.rmse = None
        self.inlier_count = 0

        camera_points = []
        destination_points = []

        for marker_id in MARKER_IDS:

            if marker_id not in camera_markers:
                return False

            camera_points.extend(
                camera_markers[marker_id]
            )

            destination_points.extend(
                projector_points[marker_id]
            )

        source = np.array(
            camera_points,
            dtype=np.float32
        )

        destination = np.array(
            destination_points,
            dtype=np.float32
        )

        matrix, mask = cv2.findHomography(
            source,
            destination,
            cv2.RANSAC,
            RANSAC_THRESHOLD
        )

        if matrix is None or mask is None:
            return False

        if not np.isfinite(matrix).all():
            return False

        if np.linalg.matrix_rank(matrix) != 3:
            return False

        inliers = mask.ravel().astype(bool)

        self.inlier_count = int(inliers.sum())

        if self.inlier_count < MIN_INLIERS:
            return False

        # Require at least three accepted
        # corners from each marker
        for marker_index in range(4):

            start = marker_index * 4

            marker_inliers = inliers[
                start:start + 4
            ]

            if marker_inliers.sum() < 3:
                return False

        # Measure calibration fitting error
        predicted = cv2.perspectiveTransform(
            source.reshape(-1, 1, 2),
            matrix
        ).reshape(-1, 2)

        if not np.isfinite(predicted).all():
            return False

        errors = np.linalg.norm(
            predicted - destination,
            axis=1
        )

        self.rmse = float(
            np.sqrt(np.mean(errors ** 2))
        )

        if self.rmse > MAX_RMSE:
            return False

        self.matrix = matrix

        return True

    # ======================================
    # 3. MAP A CAMERA POINT
    # ======================================

    def map_point(self, point):

        if self.matrix is None or point is None:
            return None

        x, y = point

        denominator = (
            self.matrix[2, 0] * x
            + self.matrix[2, 1] * y
            + self.matrix[2, 2]
        )

        if abs(denominator) < 1e-9:
            return None

        source = np.array(
            [[[x, y]]],
            dtype=np.float32
        )

        mapped = cv2.perspectiveTransform(
            source,
            self.matrix
        )

        px, py = mapped[0][0]

        if not np.isfinite([px, py]).all():
            return None

        return int(round(px)), int(round(py))

    # ======================================
    # 4. SAVE CALIBRATION DATA
    # ======================================

    def save(
        self,
        camera_size,
        projector_size,
        camera_index,
        display_index
    ):

        if self.matrix is None:
            return

        data = {
            "homography": self.matrix.tolist(),
            "rmse": self.rmse,
            "inliers": self.inlier_count,
            "camera_size": list(camera_size),
            "projector_size": list(projector_size),
            "camera_index": camera_index,
            "display_index": display_index
        }

        with open(
            CALIBRATION_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(data, file, indent=4)

        print("Calibration saved.")
        print("Location:", CALIBRATION_PATH)


# ==========================================
# 5. DRAW INDEPENDENT TEST POINTS
# ==========================================

def draw_test_points(screen, width, height):

    for x_fraction in [0.15, 0.5, 0.85]:

        for y_fraction in [0.15, 0.5, 0.85]:

            x = int(width * x_fraction)
            y = int(height * y_fraction)

            pygame.draw.circle(
                screen,
                GREY,
                (x, y),
                18,
                width=2
            )

            pygame.draw.line(
                screen,
                GREY,
                (x - 12, y),
                (x + 12, y),
                2
            )

            pygame.draw.line(
                screen,
                GREY,
                (x, y - 12),
                (x, y + 12),
                2
            )


# ==========================================
# 6. CALIBRATION AND TRACKING TEST
# ==========================================

def run(camera_index=1, display_index=1):

    pygame.init()

    camera = Camera(camera_index=camera_index)

    detector = MarkerDetector()

    calibration = Calibration()

    tracker = None

    samples = []

    calibrated = False

    running = True

    try:

        # Select the projector
        displays = pygame.display.get_desktop_sizes()

        if not 0 <= display_index < len(displays):
            raise RuntimeError("Projector not found.")

        width, height = displays[display_index]

        screen = pygame.display.set_mode(
            (width, height),
            pygame.FULLSCREEN,
            display=display_index
        )

        pygame.display.set_caption(
            "Camera Projector Calibration"
        )

        # Generate projected reference markers
        canvas, projector_points = (
            create_calibration_screen(
                detector,
                width,
                height
            )
        )

        rgb_canvas = cv2.cvtColor(
            canvas,
            cv2.COLOR_GRAY2RGB
        )

        calibration_surface = (
            pygame.surfarray.make_surface(
                rgb_canvas.swapaxes(0, 1)
            )
        )

        font = pygame.font.SysFont(
            "Arial",
            26
        )

        screen.blit(
            calibration_surface,
            (0, 0)
        )

        pygame.display.flip()

        camera.start()

        tracker = HandTracker()

        clock = pygame.time.Clock()

        # ==================================
        # 7. APPLICATION LOOP
        # ==================================

        while running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_ESCAPE:
                        running = False

                    if event.key == pygame.K_c:

                        calibrated = False
                        samples.clear()
                        calibration.matrix = None

            if not running:
                break

            frame = camera.read()

            if frame is None:
                break

            cursor = None

            # ==============================
            # 8. AUTOMATIC CALIBRATION
            # ==============================

            if not calibrated:

                screen.blit(
                    calibration_surface,
                    (0, 0)
                )

                markers = detector.detect(frame)

                detector.draw_markers(
                    frame,
                    markers
                )

                if detector.all_markers_detected(
                    markers
                ):

                    samples.append({
                        marker_id: markers[marker_id].copy()
                        for marker_id in MARKER_IDS
                    })

                else:

                    samples.clear()

                status = (
                    f"Calibration frames: "
                    f"{len(samples)}/{REQUIRED_FRAMES}"
                )

                if len(samples) >= REQUIRED_FRAMES:

                    averaged_markers = {}

                    for marker_id in MARKER_IDS:

                        averaged_markers[marker_id] = (
                            np.median(
                                [
                                    sample[marker_id]
                                    for sample in samples
                                ],
                                axis=0
                            )
                        )

                    success = calibration.calculate(
                        averaged_markers,
                        projector_points
                    )

                    samples.clear()

                    if success:

                        calibrated = True

                        print("\nCalibration successful!")

                        print("Homography matrix:")
                        print(calibration.matrix)

                        print(
                            f"RMSE: {calibration.rmse:.2f} px"
                        )

                        print(
                            f"Inliers: "
                            f"{calibration.inlier_count}/16"
                        )

                        calibration.save(
                            camera_size=(
                                frame.shape[1],
                                frame.shape[0]
                            ),
                            projector_size=(width, height),
                            camera_index=camera_index,
                            display_index=display_index
                        )

                    else:

                        status = "Calibration rejected - retrying"

            # ==============================
            # 9. FINGERTIP TRACKING
            # ==============================

            else:

                screen.fill(WHITE)

                draw_test_points(
                    screen,
                    width,
                    height
                )

                landmarks = tracker.detect(frame)

                fingertip = tracker.get_fingertip(
                    landmarks,
                    frame
                )

                tracker.draw_landmarks(
                    frame,
                    landmarks
                )

                cursor = calibration.map_point(
                    fingertip
                )

                status = "Fingertip not detected"

                if cursor is not None:

                    px, py = cursor

                    if 0 <= px < width and 0 <= py < height:

                        pygame.draw.circle(
                            screen,
                            GREEN,
                            (px, py),
                            9
                        )

                    status = f"Mapped point: {cursor}"

                label = font.render(
                    "Touch the test points | C: Recalibrate",
                    True,
                    DARK_BLUE
                )

                screen.blit(label, (20, 20))

            # ==============================
            # 10. DEBUGGING INTERFACE
            # ==============================

            cv2.putText(
                frame,
                status,
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Calibration Debug",
                frame
            )

            pygame.display.flip()

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                running = False

            if key == ord("c"):

                calibrated = False
                samples.clear()
                calibration.matrix = None

            clock.tick(60)

    finally:

        if tracker is not None:
            tracker.close()

        camera.stop()

        cv2.destroyAllWindows()

        pygame.quit()


# ==========================================
# 11. ENTRY POINT
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--camera",
        type=int,
        default=1
    )

    parser.add_argument(
        "--display",
        type=int,
        default=1
    )

    args = parser.parse_args()

    run(args.camera, args.display)
