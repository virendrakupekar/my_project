# utils/detector.py
import cv2
from ultralytics import YOLO
from paddleocr import PaddleOCR

# Load YOLO model
YOLO_MODEL_PATH = "/home/virendradk3536/license_reader_project/utils/best.pt"
yolo_model = YOLO(YOLO_MODEL_PATH)

YOLO_CONFIDENCE_THRESHOLD = 0.5

# Load PaddleOCR once
ocr = PaddleOCR(use_angle_cls=True, lang='en')


def read_license_plate(crop):
    """
    Run OCR on a cropped license plate image and return detected text + score.
    """
    results = ocr.ocr(crop, cls=True)
    texts = []
    if results:
        for line in results[0]:
            txt, score = line[1][0], line[1][1]
            if score > 0.5:
                texts.append((txt.strip(), score))
    return texts


def detect_license_plate(image_path, yolo_instance=yolo_model):
    """
    Detect license plates using YOLO and recognize text using PaddleOCR.
    Returns annotated image and list of detected plates (text, score, bbox).
    """
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    annotated = img.copy()
    final_plates = []

    results = yolo_instance(img)
    if len(results) == 0 or not hasattr(results[0], "boxes"):
        return annotated, []

    # Loop over all detected bounding boxes
    for result in results[0].boxes:
        try:
            x1, y1, x2, y2 = map(int, result.xyxy[0].tolist())
            conf = float(result.conf[0].item())
        except Exception:
            continue

        if conf < YOLO_CONFIDENCE_THRESHOLD:
            continue

        # Expand bbox slightly for OCR
        w, h = x2 - x1, y2 - y1
        margin = int(0.12 * max(w, h))
        xa, ya = max(0, x1 - margin), max(0, y1 - margin)
        xb, yb = min(img.shape[1], x2 + margin), min(img.shape[0], y2 + margin)

        plate_crop = img[ya:yb, xa:xb]

        # OCR on this bounding box
        ocr_results = read_license_plate(plate_crop)

        if ocr_results:
            for txt, score in ocr_results:
                final_plates.append((txt, score, (x1, y1, x2, y2)))
                # Draw box + text
                cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(
                    annotated, txt, (x1, max(0, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2
                )
        else:
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(
                annotated, "Not Found", (x1, max(0, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2
            )

    return annotated, final_plates

