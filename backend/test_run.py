import cv2
import numpy as np
from dct_core import embed_watermark, extract_watermark
import os

def test():
    # Create a dummy image
    img = np.random.randint(0, 256, (256, 256, 3), dtype=np.uint8)
    success, encoded = cv2.imencode('.jpg', img)
    if not success:
        return

    sig = "test_signature_123"
    
    # embed
    try:
        watermarked_bytes = embed_watermark(encoded.tobytes(), sig)
        print("Embed success")
    except Exception as e:
        print(f"Embed failed: {e}")
        return

    # test extraction without noise
    try:
        result = extract_watermark(watermarked_bytes, sig)
        print("Extract pure:", result)
    except Exception as e:
        print(f"Extract pure failed: {e}")
        
    # test extraction with JPEG compression
    nparr = np.frombuffer(watermarked_bytes, np.uint8)
    img_wm = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    success, encoded_noisy = cv2.imencode('.jpg', img_wm, [int(cv2.IMWRITE_JPEG_QUALITY), 60])
    
    try:
        result2 = extract_watermark(encoded_noisy.tobytes(), sig)
        print("Extract JPEG 60:", result2)
    except Exception as e:
        print(f"Extract noisy failed: {e}")

if __name__ == "__main__":
    test()
