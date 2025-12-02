"""
Cartoonify images using OpenCV
"""
import cv2
import numpy as np


def cartoonify_image(image, method='bilateral'):
    """
    Convert an image to cartoon style
    
    Args:
        image: Input image (numpy array)
        method: 'bilateral', 'pencil', or 'stylization'
    
    Returns:
        Cartoonified image
    """
    if method == 'bilateral':
        return cartoonify_bilateral(image)
    elif method == 'pencil':
        return cartoonify_pencil(image)
    elif method == 'stylization':
        return cartoonify_stylization(image)
    else:
        return cartoonify_bilateral(image)


def cartoonify_bilateral(image):
    """
    Cartoonify using bilateral filter and edge detection
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Apply median blur to reduce noise
    gray = cv2.medianBlur(gray, 5)
    
    # Detect edges using adaptive threshold
    edges = cv2.adaptiveThreshold(gray, 255, 
                                   cv2.ADAPTIVE_THRESH_MEAN_C,
                                   cv2.THRESH_BINARY, 9, 9)
    
    # Apply bilateral filter to smooth colors while keeping edges sharp
    color = cv2.bilateralFilter(image, 9, 300, 300)
    
    # Combine edges with colored image
    cartoon = cv2.bitwise_and(color, color, mask=edges)
    
    return cartoon


def cartoonify_pencil(image):
    """
    Cartoonify using pencil sketch effect
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Invert the grayscale image
    inverted = 255 - gray
    
    # Apply Gaussian blur
    blurred = cv2.GaussianBlur(inverted, (21, 21), 0)
    
    # Invert the blurred image
    inverted_blur = 255 - blurred
    
    # Create pencil sketch
    sketch = cv2.divide(gray, inverted_blur, scale=256.0)
    
    # Convert back to RGB
    sketch_rgb = cv2.cvtColor(sketch, cv2.COLOR_GRAY2RGB)
    
    return sketch_rgb


def cartoonify_stylization(image):
    """
    Cartoonify using stylization
    """
    # Apply stylization
    cartoon = cv2.stylization(image, sigma_s=150, sigma_r=0.25)
    
    return cartoon


def cartoonify_advanced(image):
    """
    Advanced cartoonification with multiple filters
    """
    # Ensure image is in correct format (RGB, uint8)
    if image.dtype != np.uint8:
        image = (image * 255).astype(np.uint8) if image.max() <= 1.0 else image.astype(np.uint8)
    
    # Convert RGBA to RGB if needed
    if len(image.shape) == 3 and image.shape[2] == 4:
        image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
    
    # Ensure it's RGB (3 channels)
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    
    # Reduce noise
    img = cv2.medianBlur(image, 7)
    
    # Create edge mask
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    edges = cv2.adaptiveThreshold(gray, 255,
                                   cv2.ADAPTIVE_THRESH_MEAN_C,
                                   cv2.THRESH_BINARY, 9, 9)
    
    # Apply bilateral filter multiple times for cartoon effect
    color = img.copy()
    for _ in range(2):
        color = cv2.bilateralFilter(color, 9, 300, 300)
    
    # Quantize colors
    color = quantize_colors(color, k=8)
    
    # Combine with edges
    cartoon = cv2.bitwise_and(color, color, mask=edges)
    
    return cartoon


def quantize_colors(image, k=8):
    """
    Reduce number of colors in image
    """
    # Reshape image to be a list of pixels
    pixels = image.reshape((-1, 3))
    pixels = np.float32(pixels)
    
    # Define criteria and apply kmeans
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, 
                                     cv2.KMEANS_RANDOM_CENTERS)
    
    # Convert back to 8 bit values
    centers = np.uint8(centers)
    
    # Map labels to centers
    quantized = centers[labels.flatten()]
    
    # Reshape back to original image shape
    quantized = quantized.reshape(image.shape)
    
    return quantized


def enhance_cartoon(image):
    """
    Enhance cartoon image with color adjustments
    """
    # Ensure image is uint8
    if image.dtype != np.uint8:
        image = image.astype(np.uint8)
    
    # Convert to HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    
    # Increase saturation
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.3, 0, 255).astype(np.uint8)
    
    # Increase value (brightness)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.1, 0, 255).astype(np.uint8)
    
    # Convert back to RGB
    enhanced = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    
    return enhanced


if __name__ == "__main__":
    import sys
    from PIL import Image
    
    if len(sys.argv) < 3:
        print("Usage: python cartoonify.py <input_image> <output_image> [method]")
        print("Methods: bilateral (default), pencil, stylization, advanced")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    method = sys.argv[3] if len(sys.argv) > 3 else 'bilateral'
    
    # Load image
    img = Image.open(input_path)
    img = np.array(img)
    
    # Cartoonify
    if method == 'advanced':
        cartoon = cartoonify_advanced(img)
        cartoon = enhance_cartoon(cartoon)
    else:
        cartoon = cartoonify_image(img, method)
    
    # Save
    cartoon_img = Image.fromarray(cartoon)
    cartoon_img.save(output_path)
    print(f"Cartoonified image saved to {output_path}")
