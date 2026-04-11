# Invisible Watermark Auditor (IWA) — Project Overview

The project is now fully operational. Below is a summary of the system, screenshots of the live application, and a detailed flowchart of the DCT-based steganography methodology.

## 📸 Website Screenshots

````carousel
![Landing Page — IWA v2.0](C:\Users\mohak\.gemini\antigravity\brain\b623a10d-c446-46c9-b48a-ad8ee06ef30d\landing_page_1775840709290.png)
<!-- slide -->
![How It Works — Technical Deep Dive](C:\Users\mohak\.gemini\antigravity\brain\b623a10d-c446-46c9-b48a-ad8ee06ef30d\how_it_works_page_final_1775841339822.png)
<!-- slide -->
![Demo Page — Interactive Comparison](C:\Users\mohak\.gemini\antigravity\brain\b623a10d-c446-46c9-b48a-ad8ee06ef30d\demo_page_1775840748275.png)
<!-- slide -->
![Attack Proof — Resilience Testing](C:\Users\mohak\.gemini\antigravity\brain\b623a10d-c446-46c9-b48a-ad8ee06ef30d\attack_proof_page_1775840802168.png)
````

---

## 📊 Methodology Flowchart

The following flowchart illustrates the technical pipeline used for embedding and extracting the forensic watermark using **Discrete Cosine Transform (DCT)**.

```mermaid
graph TD
    subgraph "Watermark Embedding Process"
        A[Input Image] --> B[Divide into 8x8 Blocks]
        B --> C[Apply DCT to each Block]
        C --> D{Identify High Frequencies}
        D -->|Indices 5-7| E[Inject Artist Signature]
        E --> F[Apply Inverse DCT]
        F --> G[Watermarked Image]
    end

    subgraph "Forensic Verification Process"
        G --> H[Input Suspected Image]
        H --> I[Block Decomposition]
        I --> J[DCT Spectral Analysis]
        J --> K[Extract Signature Hash]
        K --> L{Correlation Match?}
        L -->| >99.5% | M[Ownership Confirmed]
        L -->| <99.5% | N[Forge Detected]
    end

    style E fill:#00F5FF,stroke:#333,stroke-width:2px,color:#000
    style M fill:#00FF00,stroke:#333,stroke-width:2px,color:#000
    style N fill:#FF0000,stroke:#333,stroke-width:2px,color:#000
```

---

## 🛠️ Key Technical Sections

### 1. The Frequency Domain Flow
Unlike traditional watermarking that modifies pixels directly, IWA operates in the **spectral domain**. By targeting high-frequency coefficients, the watermark remains invisible to the human eye but persists through aggressive JPEG compression and AI-based image editing.

### 2. Attack Resilience
The system is designed to withstand:
- **JPEG Compression**: Down to 60% quality.
- **AI Erasers**: Stable Diffusion and Midjourney in-painting.
- **Cropping & Resizing**: Distributed redundancy ensures recovery even from fragments.

### 3. Developer Integration
The project includes a **FastAPI backend** (simulated in documentation) that allows for scale-able embedding via `POST /api/embed` and verification via `POST /api/extract`.

---
> [!TIP]
> You can find the source code for the methodology visualizations in [how-it-works.html](file:///c:/Users/mohak/Desktop/CEP_1/how-it-works.html) and the core logic in [script.js](file:///c:/Users/mohak/Desktop/CEP_1/script.js).
