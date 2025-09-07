# Oximeter Reader Setup Guide

## Quick Start

This guide will help you get the oximeter reader up and running on your system.

## Prerequisites

### 1. Install Tesseract OCR

**Windows:**
- Run the provided `install_tesseract_windows.bat` script for instructions
- Or download directly from: https://github.com/UB-Mannheim/tesseract/wiki
- Make sure to add Tesseract to your PATH during installation

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-eng
```

**macOS:**
```bash
brew install tesseract
```

### 2. Verify Tesseract Installation

```bash
tesseract --version
```

You should see version information if installed correctly.

## Installation

1. **Install dependencies:**
   ```bash
   poetry install
   ```

2. **Copy example configuration:**
   ```bash
   cp config.example.yaml config.yaml
   ```

## Configuration

### Set up detection regions interactively:

```bash
poetry run oximeter-reader --configure
```

This will:
- Open a camera window
- Show live video feed
- Allow you to draw rectangles around text areas
- Prompt for region names and descriptions
- Save configuration automatically

**Controls in configuration mode:**
- **Click and drag**: Draw detection rectangles
- **S key**: Save configuration
- **R key**: Reset all regions
- **Q key**: Quit without saving
- **ESC key**: Save and quit

## Usage

### Basic operation:
```bash
poetry run oximeter-reader
```

### With debug logging:
```bash
poetry run oximeter-reader --debug
```

### Using specific camera:
```bash
poetry run oximeter-reader --camera-index 1
```

### Custom configuration file:
```bash
poetry run oximeter-reader --config my-config.yaml
```

## Troubleshooting

### Camera Issues

**No camera detected:**
- Check camera connections
- Try different camera index: `--camera-index 1`
- On Linux, ensure user is in video group: `sudo usermod -a -G video $USER`

**Poor image quality:**
- Ensure good lighting on oximeter display
- Clean camera lens
- Adjust camera position and focus

### OCR Issues

**No text detected:**
- Verify Tesseract installation: `tesseract --version`
- Check detection regions are properly positioned
- Enable debug images in config.yaml to see preprocessed images
- Ensure oximeter display is clearly visible and well-lit

**Inaccurate text detection:**
- Adjust Tesseract configuration in config.yaml
- Try different preprocessing settings
- Ensure detection regions are tightly cropped around text

### Performance Issues (Raspberry Pi)

**Slow performance:**
- Reduce camera resolution in config.yaml
- Lower frame rate
- Disable debug image saving
- Increase GPU memory split: `sudo raspi-config`

## Configuration File Reference

```yaml
camera:
  index: 0          # Camera index
  width: 640        # Resolution width
  height: 480       # Resolution height
  fps: 30           # Frame rate

ocr:
  tesseract_config: '--oem 3 --psm 8 -c tessedit_char_whitelist=0123456789.%SpO2BPM'
  preprocess: true  # Enable image preprocessing
  confidence_threshold: 50

regions:
  spo2:
    bbox: [100, 50, 80, 30]  # [x, y, width, height]
    description: "SpO2 percentage"
    enabled: true

output:
  log_detections: true
  save_debug_images: false
  debug_image_path: 'debug_images'
```

## Testing

Run the test suite to verify installation:

```bash
poetry run pytest tests/ -v
```

All tests should pass for a successful installation.

## Support

If you encounter issues:

1. Check this troubleshooting guide
2. Verify all prerequisites are installed
3. Run with `--debug` flag for detailed logging
4. Check the main README.md for additional information

## Next Steps

1. Install Tesseract OCR if not already done
2. Run configuration mode to set up detection regions
3. Test with your oximeter device
4. Adjust configuration as needed for optimal performance
