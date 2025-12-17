# PhishGuard

AI-Powered Email Phishing Detection System using Vision-Language Model

## Overview

PhishGuard is a local AI-powered security system that detects phishing attacks in emails. It uses the Qwen3-VL-30B-A3B-Instruct vision-language model running on LM Studio to analyze both text-based emails and email screenshots.

**Key Features:**
- Dual-mode analysis (text & image)
- Local GPU processing (privacy-first)
- Detailed risk assessment with actionable recommendations
- Modern Streamlit UI
- 100-sample test dataset included

## Requirements

| Component | Requirement |
|-----------|-------------|
| GPU | 24GB VRAM (RTX 3090/4090) |
| RAM | 32GB |
| Python | 3.9+ |
| LM Studio | [lmstudio.ai](https://lmstudio.ai) |

## Quick Start

### 1. Setup LM Studio

1. Download and install [LM Studio](https://lmstudio.ai)
2. Search and download `Qwen/Qwen3-VL-30B-A3B-Instruct`
3. Start API server (default port: `12345`, can be customized)

### 2. Install PhishGuard

```bash
# Clone repository
git clone https://github.com/toprak-necat-gok/phishguard.git
cd phishguard

# Create config
cp env.example .env

# Run quick start
# Windows
scripts\quickstart.bat

# Linux/macOS
chmod +x scripts/quickstart.sh
./scripts/quickstart.sh
```

### 3. Manual Setup (Alternative)

```bash
conda activate base
pip install -r requirements.txt
streamlit run src/app.py
```

## Configuration

Create `.env` file:

```bash
# Required
LM_STUDIO_URL=http://localhost:12345/v1  # Change port if using different
LM_STUDIO_MODEL=qwen/qwen3-vl-30b

# Optional
LM_STUDIO_TEMPERATURE=0.2
LM_STUDIO_MAX_TOKENS=2048
LM_STUDIO_STREAM=false
REQUEST_TIMEOUT=120
```

## Usage

### Text Analysis
1. Select "Text Analysis" tab
2. Enter email details (sender, subject, body)
3. Click "Analyze"

### Image Analysis
1. Select "Image Analysis" tab
2. Upload email screenshot (PNG/JPG)
3. Click "Analyze"

### Analysis Results

| Field | Description |
|-------|-------------|
| `is_phishing` | true/false |
| `confidence` | 0-100% |
| `risk_level` | low/medium/high/critical |
| `attack_type` | Credential Harvesting, BEC, etc. |
| `indicators` | Detected phishing signals |
| `recommendations` | Security actions |

## Testing

```bash
# Run all tests
pytest tests/ -v

# Coverage report
pytest tests/ --cov=src --cov-report=html

# Dataset evaluation
python tests/run_evaluation.py
```

## Project Structure

```
phishguard/
├── src/
│   ├── app.py              # Streamlit application
│   ├── core/
│   │   ├── analyzer.py     # PhishingAnalyzer
│   │   ├── vlm_client.py   # LM Studio client
│   │   └── prompts.py      # Prompt templates
│   ├── models/
│   │   └── schemas.py      # Pydantic schemas
│   ├── ui/
│   │   ├── components.py   # UI components
│   │   └── styles.py       # CSS styles
│   └── utils/
│       ├── dataset_loader.py
│       ├── image_utils.py
│       └── validators.py
├── tests/                  # Test suite
├── datasets/               # Test dataset (100 samples)
├── scripts/                # Quick start scripts
├── config/                 # Settings
└── examples/               # Usage examples
```

## Troubleshooting

**LM Studio connection error:**
- Ensure LM Studio is running
- Check API server is started (Server tab)
- Verify port is not blocked (default: 12345)
- Update `LM_STUDIO_URL` in `.env` if using custom port

**VRAM error:**
- Ensure 24GB+ VRAM available
- Close other GPU applications
- Set GPU Layers: -1 in LM Studio

**Module not found:**
```bash
pip install -r requirements.txt --upgrade
```

## Performance Targets

| Metric | Target |
|--------|--------|
| Accuracy | ≥90% |
| Precision | ≥88% |
| Recall | ≥92% |
| Response Time | 3-5s |

## Authors

- **Toprak Necat Gök**
- **Tunahan Büyükgebiz**

## License

MIT License - see [LICENSE](LICENSE) file

## Acknowledgments

- [Qwen Team](https://huggingface.co/Qwen) - Qwen3-VL model
- [LM Studio](https://lmstudio.ai) - Local inference
- [Streamlit](https://streamlit.io) - UI framework
