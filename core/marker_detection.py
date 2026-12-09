import cv2
import numpy as np
import pygame
import argparse

from .camera import Camera


# ==========================================
# 1. CONFIGURATION
# ==========================================

WIDTH = 1280
HEIGHT = 720

MARKER_SIZE = 180
MARGIN = 80

REQUIRED_IDS = {0, 1, 2, 3}


# ==========================================
# 2. MARKER DETECTOR CLASS
# ==========================================

class MarkerDetector:

    def __init__(self):

        self.dictionary = (
            cv2.aruco.getPredefinedDictionary(
                cv2.aruco.DICT_4X4_50
            )
        )

        self.parameters = (
            cv2.aruco.DetectorParameters()
        )

        self.parameters.cornerRefinementMethod = (
            cv2.aruco.CORNER_REFINE_SUBPIX
        )

        self.detector = cv2.aruco.ArucoDetector(
            self.dictionary,
            self.parameters
        )

    # ======================================
    # 3. GENERATE A MARKER
    # ======================================

    def generate_marker(self, marker_id, size):

        marker = cv2.aruco.generateImageMarker(
            self.dictionary,
            marker_id,
            size
        )

        return marker

    # ======================================
    # 4. DETECT MARKERS IN A FRAME
    # ======================================

    def detect(self, frame):

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        corners, ids, rejected = (
            self.detector.detectMarkers(gray)
        )

        markers = {}

        if ids is None:
            return markers

        for marker_id, marker_corners in zip(
            ids.flatten(),
            corners
        ):

            points = marker_corners.reshape(4, 2)

            markers[int(marker_id)] = points

        return markers

    # ======================================
    # 5. CHECK REQUIRED MARKERS
    # ======================================

    def all_markers_detected(self, markers):

        return REQUIRED_IDS.issubset(
            markers.keys()
        )

    # ======================================
    # 6. DRAW DETECTED MARKERS
    # ======================================

    def draw_markers(self, frame, markers):

        for marker_id, corners in markers.items():

            points = np.round(corners).astype(
                np.int32
            )

            cv2.polylines(
                frame,
                [points],
                True,
                (0, 255, 0),
                2
            )

            center = np.mean(
                corners,
                axis=0
            )

            cx, cy = center.astype(int)

            cv2.circle(
                frame,
                (cx, cy),
                5,
                (0, 0, 255),
                -1
            )

            cv2.putText(
                frame,
                f"ID: {marker_id}",
                (cx + 10, cy - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        return frame


# ==========================================
# 7. GENERATE THE CALIBRATION SCREEN
# ==========================================

def create_calibration_screen(
    detector,
    width=WIDTH,
    height=HEIGHT
):

    canvas = np.full(
        (height, width),
        255,
        dtype=np.uint8
    )

    positions = {
        0: (MARGIN, MARGIN),

        1: (
            width - MARKER_SIZE - MARGIN,
            MARGIN
        ),

        2: (
            width - MARKER_SIZE - MARGIN,
            height - MARKER_SIZE - MARGIN
        ),

        3: (
            MARGIN,
            height - MARKER_SIZE - MARGIN
        )
    }

    projector_points = {}

    for marker_id, (x, y) in positions.items():

        marker = detector.generate_marker(
            marker_id,
            MARKER_SIZE
        )

        canvas[
            y:y + MARKER_SIZE,
            x:x + MARKER_SIZE
        ] = marker

        projector_points[marker_id] = np.array(
            [
                [x, y],
                [x + MARKER_SIZE - 1, y],
                [
                    x + MARKER_SIZE - 1,
                    y + MARKER_SIZE - 1
                ],
                [x, y + MARKER_SIZE - 1]
            ],
            dtype=np.float32
        )

    return canvas, projector_points


# ==========================================
# 8. INDEPENDENT MARKER DETECTION TEST
# ==========================================

def test_marker_detection(
    camera_index=1,
    display_index=1
):

    camera = Camera(
        camera_index=camera_index
    )

    detector = MarkerDetector()

    pygame.init()

    try:

        display_sizes = (
            pygame.display.get_desktop_sizes()
        )

        if not 0 <= display_index < len(display_sizes):

            raise RuntimeError(
                "Projector display not found. "
                "Check Windows display settings."
            )

        width, height = display_sizes[display_index]

        if min(width, height) < (
            2 * MARKER_SIZE + 2 * MARGIN
        ):

            raise RuntimeError(
                "Display resolution is too small."
            )

        screen = pygame.display.set_mode(
            (width, height),
            pygame.FULLSCREEN,
            display=display_index
        )

        pygame.display.set_caption(
            "ArUco Calibration"
        )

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

        surface = pygame.surfarray.make_surface(
            rgb_canvas.swapaxes(0, 1)
        )

        screen.blit(surface, (0, 0))

        pygame.display.flip()

        camera.start()

        clock = pygame.time.Clock()

        running = True

        previous_ids = None

        while running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_ESCAPE:
                        running = False

            frame = camera.read()

            if frame is None:
                break

            markers = detector.detect(frame)

            detector.draw_markers(
                frame,
                markers
            )

            detected_ids = sorted(
                markers.keys()
            )

            if detected_ids != previous_ids:

                print(
                    "Detected marker IDs:",
                    detected_ids
                )

                previous_ids = detected_ids

            if detector.all_markers_detected(
                markers
            ):

                status = "All 4 markers detected"

                color = (0, 255, 0)

            else:

                count = len(
                    REQUIRED_IDS.intersection(
                        markers.keys()
                    )
                )

                status = f"Detected: {count}/4"

                color = (0, 0, 255)

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

            cv2.imshow(
                "Marker Detection - Press Q to Exit",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                running = False

            clock.tick(60)

    finally:

        camera.stop()

        cv2.destroyAllWindows()

        pygame.quit()


# ==========================================
# 9. ENTRY POINT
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

    test_marker_detection(
        args.camera,
        args.display
    )
