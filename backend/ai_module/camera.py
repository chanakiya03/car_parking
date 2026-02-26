import threading
import time
import logging

logger = logging.getLogger(__name__)

# Global cv2 reference for lazy loading
cv2 = None

def _ensure_cv2():
    global cv2
    if cv2 is None:
        import cv2 as _cv2
        cv2 = _cv2
    return cv2

class CameraStream:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(CameraStream, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        self.video = None
        self.output_frame = None
        self.is_running = False
        self.thread = None
        self._lock = threading.Lock()
        self._initialized = True

    def start(self):
        if self.is_running:
            return
        
        _ensure_cv2()
        # Try to open system camera (0 is usually the default webcam)
        self.video = cv2.VideoCapture(0)
        if not self.video.isOpened():
            logger.error("Could not open system camera.")
            return False
            
        self.is_running = True
        self.thread = threading.Thread(target=self._update, args=())
        self.thread.daemon = True
        self.thread.start()
        logger.info("Camera stream started.")
        return True

    def stop(self):
        self.is_running = False
        if self.video:
            self.video.release()
        logger.info("Camera stream stopped.")

    def _update(self):
        _ensure_cv2()
        while self.is_running:
            success, frame = self.video.read()
            if success:
                with self._lock:
                    self.output_frame = frame.copy()
            else:
                logger.error("Failed to read frame from camera.")
                break
            time.sleep(0.01)  # Limit CPU usage

    def get_frame(self):
        with self._lock:
            if self.output_frame is None:
                return None
            return self.output_frame.copy()

    def get_encoded_frame(self):
        _ensure_cv2()
        frame = self.get_frame()
        if frame is None:
            return None
            
        success, jpeg = cv2.imencode('.jpg', frame)
        if not success:
            return None
        return jpeg.tobytes()

# Global camera instance
camera = CameraStream()
