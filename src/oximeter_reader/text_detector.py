"""Text detection module using OCR for reading text from images."""

import cv2
import numpy as np
import pytesseract
import logging
from typing import Optional, Dict, Any


class TextDetector:
    """Handles text detection and OCR operations."""
    
    def __init__(self, tesseract_config: Optional[str] = None):
        """Initialize text detector.
        
        Args:
            tesseract_config: Custom Tesseract configuration string
        """
        self.logger = logging.getLogger(__name__)
        
        # Default Tesseract configuration optimized for digits and simple text
        self.tesseract_config = tesseract_config or (
            '--oem 3 --psm 8 -c tessedit_char_whitelist=0123456789.%SpO2BPM'
        )
        
        # Test Tesseract installation
        try:
            pytesseract.get_tesseract_version()
            self.logger.info("Tesseract OCR initialized successfully")
            self.tesseract_available = True
        except Exception as e:
            self.logger.error(f"Tesseract not found or not working: {e}")
            self.logger.error("Please install Tesseract OCR:")
            self.logger.error("Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
            self.logger.error("Ubuntu/Debian: sudo apt install tesseract-ocr")
            self.logger.error("macOS: brew install tesseract")
            self.tesseract_available = False
            # Don't raise error immediately, allow graceful degradation
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR results.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Apply adaptive thresholding for better contrast
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Morphological operations to clean up the image
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Scale up the image for better OCR (Tesseract works better on larger images)
        scale_factor = 3
        height, width = cleaned.shape
        scaled = cv2.resize(
            cleaned, 
            (width * scale_factor, height * scale_factor), 
            interpolation=cv2.INTER_CUBIC
        )
        
        return scaled
    
    def detect_text(self, image: np.ndarray, preprocess: bool = True) -> str:
        """Detect text in the given image.
        
        Args:
            image: Input image as numpy array
            preprocess: Whether to preprocess the image (default: True)
            
        Returns:
            Detected text as string
        """
        if not self.tesseract_available:
            self.logger.warning("Tesseract not available, cannot detect text")
            return ""
            
        try:
            # Preprocess image if requested
            if preprocess:
                processed_image = self.preprocess_image(image)
            else:
                processed_image = image
            
            # Perform OCR
            text = pytesseract.image_to_string(
                processed_image, 
                config=self.tesseract_config
            )
            
            # Clean up the detected text
            cleaned_text = self._clean_text(text)
            
            self.logger.debug(f"Detected text: '{cleaned_text}'")
            return cleaned_text
            
        except Exception as e:
            self.logger.error(f"Error during text detection: {e}")
            return ""
    
    def detect_text_with_confidence(self, image: np.ndarray, preprocess: bool = True) -> Dict[str, Any]:
        """Detect text with confidence scores.
        
        Args:
            image: Input image as numpy array
            preprocess: Whether to preprocess the image (default: True)
            
        Returns:
            Dictionary containing text and confidence information
        """
        if not self.tesseract_available:
            self.logger.warning("Tesseract not available, cannot detect text")
            return {
                'text': '',
                'confidence': 0,
                'words': [],
                'word_confidences': []
            }
            
        try:
            # Preprocess image if requested
            if preprocess:
                processed_image = self.preprocess_image(image)
            else:
                processed_image = image
            
            # Get detailed OCR data
            data = pytesseract.image_to_data(
                processed_image, 
                config=self.tesseract_config,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text with confidence > 0
            words = []
            confidences = []
            
            for i, conf in enumerate(data['conf']):
                if int(conf) > 0:
                    text = data['text'][i].strip()
                    if text:
                        words.append(text)
                        confidences.append(int(conf))
            
            combined_text = ' '.join(words)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            result = {
                'text': self._clean_text(combined_text),
                'confidence': avg_confidence,
                'words': words,
                'word_confidences': confidences
            }
            
            self.logger.debug(f"Detected text with confidence: {result}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error during text detection with confidence: {e}")
            return {
                'text': '',
                'confidence': 0,
                'words': [],
                'word_confidences': []
            }
    
    def _clean_text(self, text: str) -> str:
        """Clean up detected text.
        
        Args:
            text: Raw text from OCR
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace and newlines
        cleaned = ' '.join(text.split())
        
        # Remove common OCR artifacts
        cleaned = cleaned.replace('|', '1')  # Common misread
        cleaned = cleaned.replace('O', '0')  # O vs 0 confusion in numbers
        
        return cleaned.strip()
    
    def save_debug_image(self, image: np.ndarray, filename: str):
        """Save preprocessed image for debugging.
        
        Args:
            image: Image to save
            filename: Output filename
        """
        try:
            processed = self.preprocess_image(image)
            cv2.imwrite(filename, processed)
            self.logger.debug(f"Debug image saved to {filename}")
        except Exception as e:
            self.logger.error(f"Failed to save debug image: {e}")
