# Invisible Watermark Auditor (IWA)

Embed invisible, forensic-grade, AI-proof watermarks into your images using frequency-domain steganography. Prove ownership forever.

## 🚀 Overview

**Invisible Watermark Auditor (IWA)** is a digital rights management tool that protects images against piracy and generative AI manipulation. It embeds a cryptographic signature into the **Discrete Cosine Transform (DCT)** coefficients of an image, making the watermark invisible to the naked eye but mathematically retrievable for verification.

## 🛠️ Features

-   **Invisible Injection**: Steganographic frequency-domain embedding with 0% visible noise.
-   **AI-Eraser Resilience**: Mathematically resistant to diffusion-model inpainting, generative fill, and crop/scale attacks.
-   **One-Click Audit**: Instant extraction and cryptographic proof of ownership.
-   **REST API Backend**: Fast processing using full provenance pipeline.

## 🛠️ Technology Stack

-   **Frontend**: HTML5, Vanilla JS, Custom Dark-Mode UI framework.
-   **Backend**: Python, FastAPI.
-   **Core Algorithms**: Discrete Cosine Transform (DCT) Steganography.

## 🚦 Getting Started

### 1. Start the Backend API
```bash
cd backend
python main.py
```
> Wait until you see `Application startup complete`.

### 2. Open the Frontend
```bash
python -m http.server 5500
```
Open [http://localhost:5500](http://localhost:5500) in your browser to use the auditor demo.

---

*Powered by Frequency Domain steganography.*
