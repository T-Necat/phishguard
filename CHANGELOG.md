# Changelog

All notable changes to PhishGuard are documented here.

## [1.0.0] - 2024-12-18

### Features
- **Dual-mode analysis**: Text and image-based phishing detection
- **VLM integration**: Qwen3-VL-30B-A3B-Instruct support via LM Studio
- **Modern UI**: Streamlit-based user interface
- **Risk assessment**: 4-level risk scale (low, medium, high, critical)
- **Environment variables**: `.env` configuration support
- **Test dataset**: 100 samples (50 text, 50 image)
- **Ground truth comparison**: Model evaluation with labeled data

### Technical
- Robust JSON parsing for VLM responses
- Confidence calibration in prompts
- Dynamic Streamlit state management
- Playwright-based screenshot generation
- Pydantic schema validation

### Documentation
- README with quick start guide
- Example usage scripts
- Configuration reference

---

This project uses [Semantic Versioning](https://semver.org/).
