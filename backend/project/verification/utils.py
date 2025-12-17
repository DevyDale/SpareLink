import pytesseract
from PIL import Image
import requests
from io import BytesIO

def run_tesseract_on_url(file_url):
    """
    Downloads an image/PDF from the given URL and runs Tesseract OCR.
    Returns the extracted text.
    """
    try:
        # Download the file from Supabase URL
        response = requests.get(file_url)
        response.raise_for_status()

        # Open the image (Tesseract works on images)
        img = Image.open(BytesIO(response.content))

        # Run OCR
        text = pytesseract.image_to_string(img)
        return text
    except Exception as e:
        print(f"OCR failed: {e}")
        return ""