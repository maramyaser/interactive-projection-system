import cv2
import time
import argparse


# ==========================================
# 1. CAMERA CLASS
# ==========================================

class Camera:

    def __init__(
        self,
        camera_index=0,
        width=1280,
        height=720,
        fps=30
    ):

        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps

        self.capture = None

    # ======================================
    # 2. OPEN THE CAMERA
    # ======================================

    def start(self):

        self.capture = cv2.VideoCapture(
            self.camera_index,
            cv2.CAP_DSHOW
        )

        if not self.capture.isOpened():

            self.capture.release()
            self.capture = None

            raise RuntimeError(
                "Unable to open the camera."
            )

        # Request camera settings
        self.capture.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*"MJPG")
        )

        self.capture.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            self.width
        )

        self.capture.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            self.height
        )

        self.capture.set(
            cv2.CAP_PROP_FPS,
            self.fps
        )

        print("Camera started successfully.")

        print(
            "Resolution:",
            int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "x",
            int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        )

        print(
            "Reported FPS:",
            self.capture.get(cv2.CAP_PROP_FPS)
        )

    # ======================================
    # 3. READ A CAMERA FRAME
    # ======================================

    def read(self):

        if self.capture is None:
            return None

        success, frame = self.capture.read()

        if not success:
            return None

        return frame

    # ======================================
    # 4. RELEASE CAMERA RESOURCES
    # ======================================

    def stop(self):

        if self.capture is not None:

            self.capture.release()
            self.capture = None

            print("Camera stopped.")


# ==========================================
# 5. INDEPENDENT CAMERA TEST
# ==========================================

def test_camera(camera_index=0):

    camera = Camera(
        camera_index=camera_index,
        width=1280,
        height=720,
        fps=30
    )

    frame_count = 0
    measured_fps = 0.0

    start_time = time.perf_counter()

    try:

        camera.start()

        start_time = time.perf_counter()

        while True:

            frame = camera.read()

            if frame is None:

                print("Failed to capture frame.")
                break

            frame_count += 1

            current_time = time.perf_counter()
            elapsed_time = current_time - start_time

            # Calculate FPS every second
            if elapsed_time >= 1.0:

                measured_fps = (
                    frame_count / elapsed_time
                )

                frame_count = 0
                start_time = current_time

            # Display FPS on the camera image
            cv2.putText(
                frame,
                f"FPS: {measured_fps:.1f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Camera Test - Press Q to Exit",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break

    finally:

        camera.stop()
        cv2.destroyAllWindows()


# ==========================================
# 6. ENTRY POINT
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--camera",
        type=int,
        default=0
    )

    args = parser.parse_args()

    test_camera(args.camera)
