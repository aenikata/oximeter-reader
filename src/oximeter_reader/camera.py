"""Camera interface for capturing frames from the camera."""

import cv2
import logging
import numpy as np
from typing import Optional


class CameraReader:
    """Handles camera operations for capturing frames."""
    
    def __init__(self, camera_index: int = 0):
        """Initialize camera reader.
        
        Args:
            camera_index: Index of the camera to use (default: 0)
        """
        self.camera_index = camera_index
        self.cap = None
        self.logger = logging.getLogger(__name__)
        self._initialize_camera()
    
    def _initialize_camera(self):
        """Initialize the camera capture."""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                raise RuntimeError(f"Cannot open camera {self.camera_index}")
            
            # Set camera properties for better performance on Raspberry Pi
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Test capture
            ret, frame = self.cap.read()
            if not ret:
                raise RuntimeError("Failed to capture test frame")
            
            self.logger.info(f"Camera {self.camera_index} initialized successfully")
            self.logger.info(f"Frame size: {frame.shape[1]}x{frame.shape[0]}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize camera: {e}")
            if self.cap:
                self.cap.release()
            raise
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """Capture a single frame from the camera.
        
        Returns:
            Captured frame as numpy array, or None if capture failed
        """
        if not self.cap or not self.cap.isOpened():
            self.logger.error("Camera not initialized or not opened")
            return None
        
        ret, frame = self.cap.read()
        if not ret:
            self.logger.warning("Failed to capture frame")
            return None
        
        return frame
    
    def get_frame_size(self) -> tuple[int, int]:
        """Get the current frame size.
        
        Returns:
            Tuple of (width, height)
        """
        if not self.cap or not self.cap.isOpened():
            return (0, 0)
        
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return (width, height)
    
    def is_opened(self) -> bool:
        """Check if camera is opened and ready.
        
        Returns:
            True if camera is ready, False otherwise
        """
        return self.cap is not None and self.cap.isOpened()
    
    def release(self):
        """Release the camera resources."""
        if self.cap:
            self.cap.release()
            self.logger.info("Camera released")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release()
