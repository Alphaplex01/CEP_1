from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import Response, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import uvicorn
import time
from dct_core import embed_watermark, extract_watermark, get_signature_info, zk_verify, blind_detect, compute_phash, compare_phash

app = FastAPI(title="Invisible Watermark Auditor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Signature-Hash", "X-Bit-Length", "X-Algorithm", "X-Redundancy", "X-PHash"],
)

# In-memory provenance log (session-scoped)
provenance_log = []

# Artist registry: maps signature_hash -> {artist_name, phash, timestamp}
artist_registry = {}

@app.get("/health")
def health_check():
    return {"status": "operational", "version": "2.0"}

@app.post("/api/embed")
async def embed_endpoint(
    image: UploadFile = File(...),
    signature: str = Form(...)
):
    try:
        contents = await image.read()
        watermarked_bytes = embed_watermark(contents, signature)
        sig_info = get_signature_info(signature)
        phash = compute_phash(contents)
        
        # Register artist in registry
        artist_registry[sig_info["signature_hash"]] = {
            "artist_name": signature,
            "phash_original": phash,
            "timestamp": time.time()
        }
        
        # Log provenance event
        provenance_log.append({
            "action": "embed",
            "timestamp": time.time(),
            "filename": image.filename,
            "signature_hash": sig_info["signature_hash"],
            "algorithm": sig_info["algorithm"],
            "bit_length": sig_info["bit_length"],
            "phash": phash
        })
        
        return Response(
            content=watermarked_bytes, 
            media_type="image/jpeg",
            headers={
                "Content-Disposition": f"attachment; filename=protected_{image.filename}",
                "X-Signature-Hash": sig_info["signature_hash"],
                "X-Bit-Length": str(sig_info["bit_length"]),
                "X-Algorithm": sig_info["algorithm"],
                "X-Redundancy": sig_info["redundancy"],
                "X-PHash": phash
            }
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/extract")
async def extract_endpoint(
    image: UploadFile = File(...),
    signature: str = Form(...)
):
    try:
        contents = await image.read()
        result = extract_watermark(contents, signature)
        
        # Log provenance event
        provenance_log.append({
            "action": "extract",
            "timestamp": time.time(),
            "filename": image.filename,
            "detected": result["detected"],
            "confidence": result["confidence"],
            "extracted_hash": result["extracted_hash"]
        })
        
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/signature-info")
async def signature_info_endpoint(
    signature: str = Form(...)
):
    try:
        info = get_signature_info(signature)
        return JSONResponse(content=info)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/batch-extract")
async def batch_extract_endpoint(
    images: List[UploadFile] = File(...),
    signature: str = Form(...)
):
    try:
        results = []
        for img in images:
            contents = await img.read()
            result = extract_watermark(contents, signature)
            result["filename"] = img.filename
            results.append(result)
            
            provenance_log.append({
                "action": "batch-extract",
                "timestamp": time.time(),
                "filename": img.filename,
                "detected": result["detected"],
                "confidence": result["confidence"],
                "extracted_hash": result["extracted_hash"]
            })
        
        detected_count = sum(1 for r in results if r["detected"])
        summary = {
            "total": len(results),
            "detected": detected_count,
            "clean": len(results) - detected_count,
            "results": results
        }
        return JSONResponse(content=summary)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/zk-verify")
async def zk_verify_endpoint(
    image: UploadFile = File(...),
    target_hash: str = Form(...)
):
    try:
        contents = await image.read()
        result = zk_verify(contents, target_hash)
        
        provenance_log.append({
            "action": "zk-verify",
            "timestamp": time.time(),
            "filename": image.filename,
            "zk_verified": result["zk_verified"],
            "proof_type": result["proof_type"]
        })
        
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/api/provenance")
def get_provenance():
    return JSONResponse(content={"events": provenance_log})

@app.delete("/api/provenance")
def clear_provenance():
    provenance_log.clear()
    return JSONResponse(content={"status": "cleared"})

@app.post("/api/blind-detect")
async def blind_detect_endpoint(
    image: UploadFile = File(...)
):
    """Detect watermark presence WITHOUT a key. Auto-looks up artist registry."""
    try:
        contents = await image.read()
        result = blind_detect(contents)
        phash = compute_phash(contents)
        result["phash"] = phash
        
        # Look up extracted hash in artist registry
        extracted = result.get("extracted_hash", "")
        owner = None
        for sig_hash, info in artist_registry.items():
            # The extracted hash from blind detect is the raw bitstream hash.
            # We need to check if any registered artist's signature produces this hash.
            # Since we store the SHA-256 of the key, and the watermark stores the SHA-256 bits,
            # the extracted_hash from a watermarked image == the SHA-256 hex of the artist key.
            if sig_hash == extracted:
                owner = info
                break
        
        if owner:
            result["owner_identified"] = True
            result["owner_name"] = owner["artist_name"]
            result["owner_phash"] = owner.get("phash_original", "")
            result["registered_at"] = owner.get("timestamp", 0)
        else:
            result["owner_identified"] = False
            result["owner_name"] = None
        
        # Log provenance
        provenance_log.append({
            "action": "blind-detect",
            "timestamp": time.time(),
            "filename": image.filename,
            "is_watermarked": result["is_watermarked"],
            "bias_score": result["bias_score"],
            "owner_identified": result["owner_identified"],
            "owner_name": result.get("owner_name")
        })
        
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/phash")
async def phash_endpoint(
    image: UploadFile = File(...)
):
    """Compute perceptual hash for an image."""
    try:
        contents = await image.read()
        phash = compute_phash(contents)
        return JSONResponse(content={"phash": phash, "algorithm": "DCT-pHash-64bit"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/api/registry")
def get_registry():
    """Get all registered artists."""
    entries = []
    for sig_hash, info in artist_registry.items():
        entries.append({
            "signature_hash": sig_hash,
            "artist_name": info["artist_name"],
            "phash_original": info.get("phash_original", ""),
            "registered_at": info.get("timestamp", 0)
        })
    return JSONResponse(content={"artists": entries, "total": len(entries)})

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
