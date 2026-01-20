import cv2
import numpy as np

def process_image_to_polygon(image_path, reference_width_ft=None):
    img = cv2.imread(image_path)
    if img is None: raise ValueError("Image not found")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 1. HEAVY CLEANING (Removes text and dashed lines)
    # Blur removes small noise (text)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)
    # Inverse Threshold (Black lines become White blobs)
    _, thresh = cv2.threshold(blurred, 127, 255, cv2.THRESH_BINARY_INV)
    
    # Dilate (Thicken lines to close any gaps)
    kernel = np.ones((5,5), np.uint8)
    thresh = cv2.dilate(thresh, kernel, iterations=2)

    # 2. FIND CONTOURS
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        print("❌ ERROR: No shape detected!")
        return []

    # Filter: Ignore tiny spots (noise)
    valid_contours = [c for c in contours if cv2.contourArea(c) > 500]
    if not valid_contours:
         print("❌ ERROR: Only tiny noise found. Draw a thicker, bigger box!")
         return []

    # Pick the largest one (The Plot)
    largest = max(valid_contours, key=cv2.contourArea)

    # 3. SMOOTHING
    epsilon = 0.01 * cv2.arcLength(largest, True) # Sensitivity
    approx = cv2.approxPolyDP(largest, epsilon, True)
    pixel_points = [p[0] for p in approx]

    # 4. CENTER THE SHAPE (Normalization)
    # This prevents the "Blank Screen" issue by moving shape to (0,0)
    xs = [p[0] for p in pixel_points]
    ys = [p[1] for p in pixel_points]
    min_x, min_y = min(xs), min(ys)
    
    # Shift points so top-left starts at 0,0
    centered_points = [(x - min_x, y - min_y) for x, y in pixel_points]
    
    pixel_width = max(xs) - min(xs)
    
    # 5. SCALE LOGIC
    if reference_width_ft:
        # Avoid division by zero
        if pixel_width < 10: 
            print("⚠️ WARNING: Shape is too thin/small in image.")
        
        scale = reference_width_ft / pixel_width
        print(f"   > DEBUG: Scale Factor: {scale:.4f}")
        
        final_coords = [(round(p[0]*scale, 2), round(p[1]*scale, 2)) for p in centered_points]
        return final_coords
    
    return centered_points