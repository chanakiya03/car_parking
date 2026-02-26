"""
AI-Based Number Plate Detection Module
Uses OpenCV + YOLOv8 + EasyOCR for Automatic Number Plate Recognition (ANPR)
"""

import os
import re
import logging

logger = logging.getLogger(__name__)

# Lazy imports for heavy AI libraries
cv2 = None
np = None


def _ensure_imports():
    """Lazy import heavy libraries only when needed."""
    global cv2, np
    if cv2 is None:
        import cv2 as _cv2
        import numpy as _np
        cv2 = _cv2
        np = _np

# Lazy-loaded globals
_yolo_model = None
_ocr_reader = None


def _get_yolo_model():
    """Lazy load YOLOv8 model."""
    global _yolo_model
    if _yolo_model is None:
        try:
            from ultralytics import YOLO
            # Use a pre-trained YOLOv8 nano model
            # For production, use a license-plate-specific model
            _yolo_model = YOLO('yolov8n.pt')
            logger.info("YOLOv8 model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load YOLOv8 model: {e}")
            raise
    return _yolo_model


def _get_ocr_reader():
    """Lazy load EasyOCR reader."""
    global _ocr_reader
    if _ocr_reader is None:
        try:
            import easyocr
            _ocr_reader = easyocr.Reader(['en'], gpu=False)
            logger.info("EasyOCR reader initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            raise
    return _ocr_reader


def preprocess_plate(plate_img):
    """
    Preprocess cropped number plate image for better OCR accuracy.
    Steps: grayscale → resize → threshold → denoise
    """
    _ensure_imports()
    # Convert to grayscale
    gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)

    # Resize for better OCR
    height, width = gray.shape
    if width < 200:
        scale = 200 / width
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    # Apply bilateral filter to reduce noise while keeping edges
    denoised = cv2.bilateralFilter(gray, 11, 17, 17)

    # Apply adaptive thresholding
    thresh = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 11, 2
    )

    return thresh


def clean_plate_text(text):
    """
    Clean and format detected number plate text.
    Removes special characters and standardizes format.
    """
    # Remove non-alphanumeric characters
    cleaned = re.sub(r'[^A-Za-z0-9]', '', text)
    # Convert to uppercase
    cleaned = cleaned.upper()
    return cleaned


def detect_vehicle_number(image_path):
    """
    Main ANPR pipeline function.
    
    Input: Path to image file
    Output: {
        'vehicle_number': str,
        'confidence_score': float,
        'success': bool,
        'message': str
    }
    
    Pipeline steps:
    1. Load image with OpenCV
    2. Detect plate region with YOLOv8
    3. Crop plate region
    4. Preprocess (grayscale, threshold, denoise)
    5. Extract text with EasyOCR
    6. Clean and format text
    7. Return result as JSON
    """
    result = {
        'vehicle_number': '',
        'confidence_score': 0.0,
        'success': False,
        'message': ''
    }

    try:
        _ensure_imports()
        # Step 1: Load image
        if not os.path.exists(image_path):
            result['message'] = 'Image file not found'
            return result

        img = cv2.imread(image_path)
        if img is None:
            result['message'] = 'Failed to load image'
            return result

        logger.info(f"Image loaded: {img.shape}")

        # Step 2: Try YOLOv8 detection first
        plate_img = None
        yolo_confidence = 0.0

        try:
            model = _get_yolo_model()
            results = model(img, verbose=False)

            for r in results:
                for box in r.boxes:
                    conf = float(box.conf[0])
                    if conf > 0.3:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        # Add padding
                        pad = 10
                        y1 = max(0, y1 - pad)
                        y2 = min(img.shape[0], y2 + pad)
                        x1 = max(0, x1 - pad)
                        x2 = min(img.shape[1], x2 + pad)
                        plate_img = img[y1:y2, x1:x2]
                        yolo_confidence = conf
                        break
                if plate_img is not None:
                    break
        except Exception as e:
            logger.warning(f"YOLOv8 detection failed, using full image: {e}")

        # Fallback: use full image if no plate detected
        if plate_img is None:
            plate_img = img
            yolo_confidence = 0.5
            logger.info("No plate detected by YOLO, using full image for OCR")

        # Step 3-4: Preprocess
        processed = preprocess_plate(plate_img)

        # Step 5: Extract text with EasyOCR
        reader = _get_ocr_reader()

        # Try OCR on both processed and original plate image
        ocr_results = reader.readtext(processed)
        if not ocr_results:
            ocr_results = reader.readtext(plate_img)

        if not ocr_results:
            result['message'] = 'No text detected in the image'
            return result

        # Step 6: Combine and clean all detected text
        all_text = ''
        total_confidence = 0.0
        count = 0

        for detection in ocr_results:
            text = detection[1]
            confidence = detection[2]
            cleaned = clean_plate_text(text)
            if len(cleaned) >= 2:  # Filter out noise
                all_text += cleaned
                total_confidence += confidence
                count += 1

        if not all_text:
            result['message'] = 'No valid text extracted'
            return result

        avg_confidence = total_confidence / count if count > 0 else 0.0
        combined_confidence = (yolo_confidence + avg_confidence) / 2

        # Step 7: Return result
        result['vehicle_number'] = all_text
        result['confidence_score'] = round(combined_confidence, 2)
        result['success'] = True
        result['message'] = 'Vehicle number detected successfully'

        logger.info(f"Detected: {all_text} (confidence: {combined_confidence:.2f})")

    except Exception as e:
        logger.error(f"ANPR pipeline error: {e}")
        result['message'] = f'Detection error: {str(e)}'

    return result


def detect_from_bytes(image_bytes):
    """
    Detect vehicle number from image bytes (for upload handling).
    """
    _ensure_imports()
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return {
                'vehicle_number': '',
                'confidence_score': 0.0,
                'success': False,
                'message': 'Failed to decode image'
            }

        # Save temporarily for processing
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
            cv2.imwrite(tmp.name, img)
            result = detect_vehicle_number(tmp.name)
            os.unlink(tmp.name)
            return result

    except Exception as e:
        return {
            'vehicle_number': '',
            'confidence_score': 0.0,
            'success': False,
            'message': f'Error processing image: {str(e)}'
        }


def detect_from_frame(img):
    """
    Detect vehicle number directly from a numpy image frame.
    """
    _ensure_imports()
    try:
        if img is None:
            return {
                'vehicle_number': '',
                'confidence_score': 0.0,
                'success': False,
                'message': 'No frame provided'
            }

        import tempfile
        import os
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
            cv2.imwrite(tmp.name, img)
            result = detect_vehicle_number(tmp.name)
            os.unlink(tmp.name)
            return result

    except Exception as e:
        return {
            'vehicle_number': '',
            'confidence_score': 0.0,
            'success': False,
            'message': f'Error processing frame: {str(e)}'
        }
