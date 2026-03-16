import cv2
import numpy as np
import hashlib

def _string_to_bits(s: str) -> np.ndarray:
    """Convert a string into an array of bits (0s and 1s)."""
    # Use SHA-256 hash of the string to create a reproducible bitstream of 256 bits
    h = hashlib.sha256(s.encode('utf-8')).hexdigest()
    # Convert hex to binary string
    bin_str = bin(int(h, 16))[2:].zfill(256)
    return np.array([int(b) for b in bin_str], dtype=np.uint8)

def _bits_to_string(bits: np.ndarray) -> str:
    """Convert an array of bits back to a hex string."""
    bit_str = ''.join(str(b) for b in bits)
    # Convert binary to hex
    return hex(int(bit_str, 2))[2:].zfill(64)

def embed_watermark(image_bytes: bytes, signature: str, alpha: float = 10.0) -> bytes:
    """Embeds a signature into the high-frequency DCT coefficients of an image."""
    # 1. Decode image bytes
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image provided")

    # 2. Convert to YCrCb space (embed in Y channel)
    ycbcr = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    y_channel = np.float32(ycbcr[:, :, 0])
    
    # Pad to multiple of 8
    h, w = y_channel.shape
    h_pad = h + (8 - h % 8) % 8
    w_pad = w + (8 - w % 8) % 8
    
    if h_pad != h or w_pad != w:
        y_padded = np.pad(y_channel, ((0, h_pad - h), (0, w_pad - w)), mode='edge')
    else:
        y_padded = y_channel.copy()

    # 3. Generate bit sequence (256 bits)
    bits = _string_to_bits(signature)
    bit_len = len(bits)
    
    # 4. Perform Block DCT and Embedding
    y_dct = np.zeros_like(y_padded)
    # Target high-frequency indices (typically u+v >= something). Let's pick a few specific ones.
    # To keep it simple, we modify position (5,5) in each block
    u, v = 5, 5
    
    bit_idx = 0
    blocks_modified = 0
    
    for i in range(0, h_pad, 8):
        for j in range(0, w_pad, 8):
            block = y_padded[i:i+8, j:j+8]
            dct_block = cv2.dct(block)
            
            # Embed bit
            bit = bits[bit_idx % bit_len]
            # Simple modulation: if bit is 1, make the coefficient positive, else negative
            # In a real system, you'd use spread spectrum or QIM. We use a simple additive robust scheme here.
            coeff = dct_block[u, v]
            if bit == 1:
                dct_block[u, v] = abs(coeff) + alpha
            else:
                dct_block[u, v] = -abs(coeff) - alpha
                
            y_dct[i:i+8, j:j+8] = cv2.idct(dct_block)
            bit_idx += 1
            blocks_modified += 1

    # 5. Reconstruct Image
    # Unpad
    y_recon = y_dct[:h, :w]
    y_recon = np.clip(y_recon, 0, 255)
    
    ycbcr[:, :, 0] = np.uint8(y_recon)
    watermarked_img = cv2.cvtColor(ycbcr, cv2.COLOR_YCrCb2BGR)
    
    # 6. Encode back to bytes (JPEG)
    # Save with high quality to preserve high-frequency DCT coefficients
    success, encoded_img = cv2.imencode('.jpg', watermarked_img, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
    if not success:
        raise BaseException("Failed to encode image")
        
    return encoded_img.tobytes()

def extract_watermark(image_bytes: bytes, expected_signature: str) -> dict:
    """Extracts the watermark bitstream and checks if it matches expected signature."""
    # 1. Decode image bytes
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image provided")

    ycbcr = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    y_channel = np.float32(ycbcr[:, :, 0])
    
    h, w = y_channel.shape
    h_pad = h + (8 - h % 8) % 8
    w_pad = w + (8 - w % 8) % 8
    if h_pad != h or w_pad != w:
         y_padded = np.pad(y_channel, ((0, h_pad - h), (0, w_pad - w)), mode='edge')
    else:
         y_padded = y_channel.copy()

    # Extracted bits array (aggregate over all blocks)
    bit_counts = np.zeros(256)
    
    u, v = 5, 5
    bit_idx = 0
    
    for i in range(0, h_pad, 8):
        for j in range(0, w_pad, 8):
            block = y_padded[i:i+8, j:j+8]
            dct_block = cv2.dct(block)
            
            coeff = dct_block[u, v]
            
            # Decode logic
            extracted_bit = 1 if coeff >= 0 else 0
            
            # Majority voting across redundantly embedded bits
            if extracted_bit == 1:
                bit_counts[bit_idx % 256] += 1
            else:
                bit_counts[bit_idx % 256] -= 1
                
            bit_idx += 1
            
    # Resolve extracted bits
    extracted_bits = np.array([1 if count > 0 else 0 for count in bit_counts], dtype=np.uint8)
    extracted_hex = _bits_to_string(extracted_bits)
    
    # Compare with expected signature
    expected_bits = _string_to_bits(expected_signature)
    
    # Calculate Correlation / Match percentage
    matches = np.sum(extracted_bits == expected_bits)
    confidence = (matches / 256.0) * 100.0
    
    # Determine if detected based on threshold (e.g., > 75% match is highly unlikely by chance)
    threshold = 75.0
    detected = confidence >= threshold
    
    return {
        "detected": bool(detected),
        "confidence": float(confidence),
        "extracted_hash": extracted_hex,
        "target_blocks_scanned": int(bit_idx)
    }

def get_signature_info(signature: str) -> dict:
    """Returns the SHA-256 hash and metadata for a given signature key."""
    bits = _string_to_bits(signature)
    sig_hash = hashlib.sha256(signature.encode('utf-8')).hexdigest()
    return {
        "signature_hash": sig_hash,
        "bit_length": int(len(bits)),
        "algorithm": "SHA-256 -> DCT-HF-5,5",
        "redundancy": "block-cyclic"
    }

def zk_verify(image_bytes: bytes, target_hash: str) -> dict:
    """Zero-knowledge verify: check if the extracted watermark hash matches a 
    provided target hash WITHOUT needing the raw signature key."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image provided")

    ycbcr = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    y_channel = np.float32(ycbcr[:, :, 0])
    
    h, w = y_channel.shape
    h_pad = h + (8 - h % 8) % 8
    w_pad = w + (8 - w % 8) % 8
    if h_pad != h or w_pad != w:
         y_padded = np.pad(y_channel, ((0, h_pad - h), (0, w_pad - w)), mode='edge')
    else:
         y_padded = y_channel.copy()

    bit_counts = np.zeros(256)
    u, v = 5, 5
    bit_idx = 0
    
    for i in range(0, h_pad, 8):
        for j in range(0, w_pad, 8):
            block = y_padded[i:i+8, j:j+8]
            dct_block = cv2.dct(block)
            coeff = dct_block[u, v]
            extracted_bit = 1 if coeff >= 0 else 0
            if extracted_bit == 1:
                bit_counts[bit_idx % 256] += 1
            else:
                bit_counts[bit_idx % 256] -= 1
            bit_idx += 1
            
    extracted_bits = np.array([1 if count > 0 else 0 for count in bit_counts], dtype=np.uint8)
    extracted_hex = _bits_to_string(extracted_bits)
    
    # Compare extracted hash against the target hash (ZK: we never see the raw key)
    match = extracted_hex == target_hash
    
    return {
        "zk_verified": bool(match),
        "extracted_hash": extracted_hex,
        "target_hash": target_hash,
        "blocks_scanned": int(bit_idx),
        "proof_type": "hash-comparison-zk"
    }

def blind_detect(image_bytes: bytes) -> dict:
    """Detect watermark presence WITHOUT knowing the artist key.
    Works by measuring DCT coefficient bias — watermarked images show
    strong non-random patterns, unwatermarked images show ~50% random bias."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise ValueError("Invalid image provided")

    ycbcr = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    y_channel = np.float32(ycbcr[:, :, 0])
    
    h, w = y_channel.shape
    h_pad = h + (8 - h % 8) % 8
    w_pad = w + (8 - w % 8) % 8
    if h_pad != h or w_pad != w:
        y_padded = np.pad(y_channel, ((0, h_pad - h), (0, w_pad - w)), mode='edge')
    else:
        y_padded = y_channel.copy()

    # Extract bits from DCT coefficients
    bit_counts = np.zeros(256)
    u, v = 5, 5
    bit_idx = 0
    total_positive = 0
    total_negative = 0
    
    for i in range(0, h_pad, 8):
        for j in range(0, w_pad, 8):
            block = y_padded[i:i+8, j:j+8]
            dct_block = cv2.dct(block)
            coeff = dct_block[u, v]
            if coeff >= 0:
                bit_counts[bit_idx % 256] += 1
                total_positive += 1
            else:
                bit_counts[bit_idx % 256] -= 1
                total_negative += 1
            bit_idx += 1

    # Extract the watermark hash (regardless of key)
    extracted_bits = np.array([1 if count > 0 else 0 for count in bit_counts], dtype=np.uint8)
    extracted_hex = _bits_to_string(extracted_bits)
    
    # Measure bit bias — how strongly biased are the coefficients?
    # Watermarked images: each bit position has a strong majority (most counts >> 0 or << 0)
    # Unwatermarked images: counts hover near 0 (random)
    total_blocks = total_positive + total_negative
    abs_biases = np.abs(bit_counts)
    rounds_per_bit = total_blocks / 256.0 if total_blocks > 0 else 1.0
    
    # Average bias: what fraction of rounds agree for each bit?
    avg_agreement = float(np.mean(abs_biases) / rounds_per_bit) if rounds_per_bit > 0 else 0.0
    # Scale to 0-100 (50% = random, 100% = perfect watermark)
    bias_score = float(min(100.0, (avg_agreement * 50.0) + 50.0))
    
    # Detection threshold: > 65% bias means watermark is likely present
    is_watermarked = bias_score > 65.0
    
    return {
        "is_watermarked": bool(is_watermarked),
        "bias_score": round(bias_score, 2),
        "extracted_hash": extracted_hex,
        "blocks_scanned": int(bit_idx),
        "total_positive": int(total_positive),
        "total_negative": int(total_negative),
        "detection_method": "DCT-bias-analysis"
    }

def compute_phash(image_bytes: bytes) -> str:
    """Compute a 64-bit perceptual hash (pHash) using DCT.
    This hash survives resizing, compression, and minor modifications."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
    
    if img is None:
        raise ValueError("Invalid image provided")
    
    # Resize to 32x32
    resized = cv2.resize(img, (32, 32), interpolation=cv2.INTER_AREA)
    
    # Compute DCT of the 32x32 image
    dct_result = cv2.dct(np.float32(resized))
    
    # Take the top-left 8x8 (low-frequency components)
    dct_low = dct_result[:8, :8]
    
    # Compute median (excluding the DC coefficient at [0,0])
    dct_flat = dct_low.flatten()[1:]  # skip DC
    median_val = float(np.median(dct_flat))
    
    # Generate hash: each bit = 1 if above median, 0 if below
    hash_bits = []
    for i in range(8):
        for j in range(8):
            if i == 0 and j == 0:
                hash_bits.append(0)  # skip DC
            else:
                hash_bits.append(1 if dct_low[i, j] > median_val else 0)
    
    # Convert to hex string
    hash_int = 0
    for b in hash_bits:
        hash_int = (hash_int << 1) | b
    
    return format(hash_int, '016x')

def compare_phash(hash1: str, hash2: str) -> dict:
    """Compare two perceptual hashes and return similarity."""
    int1 = int(hash1, 16)
    int2 = int(hash2, 16)
    
    # Hamming distance
    xor = int1 ^ int2
    distance = bin(xor).count('1')
    similarity = float((64 - distance) / 64.0 * 100.0)
    
    return {
        "hash1": hash1,
        "hash2": hash2,
        "hamming_distance": int(distance),
        "similarity": round(similarity, 2),
        "is_same_image": distance <= 10  # threshold: 10 bits difference
    }
