# Oximeter Reader

A Python application for reading and detecting text from pulse oximeter displays using camera input and OCR (Optical Character Recognition). Designed to run on Raspberry Pi Zero and other systems.

## Features

- **Camera Integration**: Captures live video from connected cameras
- **Text Detection**: Uses Tesseract OCR to read text from specific regions of the image
- **Interactive Configuration**: Visual interface to define detection regions by drawing boxes
- **YAML Configuration**: Flexible configuration management
- **Raspberry Pi Optimized**: Lightweight and efficient for embedded systems
- **Real-time Processing**: Continuous monitoring and text extraction

## Requirements

### System Dependencies

- Python 3.9 or higher
- OpenCV (cv2)
- Tesseract OCR engine

### For Raspberry Pi Zero

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install system dependencies
sudo apt install -y python3-pip python3-venv
sudo apt install -y tesseract-ocr tesseract-ocr-eng
sudo apt install -y libopencv-dev python3-opencv
sudo apt install -y libatlas-base-dev libhdf5-dev libhdf5-serial-dev
sudo apt install -y libjasper-dev libqtgui4 libqt4-test

# Enable camera (if using Pi camera)
sudo raspi-config
# Navigate to Interface Options > Camera > Enable
```

### For Other Systems

**Ubuntu/Debian:**
```bash
sudo apt install tesseract-ocr tesseract-ocr-eng
sudo apt install python3-opencv
```

**macOS:**
```bash
brew install tesseract
brew install opencv
```

**Windows:**
- Install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
- Add Tesseract to your PATH

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/aenikata/oximeter-reader.git
   cd oximeter-reader
   ```

2. **Install Poetry (if not already installed):**
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

3. **Install dependencies:**
   ```bash
   poetry install
   ```

4. **Activate the virtual environment:**
   ```bash
   poetry shell
   ```

## Configuration

### Initial Setup

1. **Copy the example configuration:**
   ```bash
   cp config.example.yaml config.yaml
   ```

2. **Run configuration mode to set up detection regions:**
   ```bash
   oximeter-reader --configure
   ```

   This will:
   - Open a camera window showing the live feed
   - Allow you to draw rectangles around text areas
   - Prompt you to name each region
   - Save the configuration automatically

### Configuration File

The `config.yaml` file contains all settings:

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

## Usage

### Basic Operation

```bash
# Run with default configuration
oximeter-reader

# Use custom configuration file
oximeter-reader --config my-config.yaml

# Enable debug logging
oximeter-reader --debug

# Use specific camera
oximeter-reader --camera-index 1
```

### Configuration Mode

```bash
# Set up detection regions interactively
oximeter-reader --configure

# Configure with specific camera
oximeter-reader --configure --camera-index 1
```

**Configuration Mode Controls:**
- **Click and drag**: Draw detection rectangles
- **S key**: Save configuration
- **R key**: Reset all regions
- **Q key**: Quit without saving
- **ESC key**: Save and quit

### Command Line Options

```
Options:
  -c, --config PATH       Configuration file path (default: config.yaml)
  --configure            Run configuration mode
  --debug                Enable debug logging
  --camera-index INTEGER Camera index (default: 0)
  --help                 Show help message
```

## Development

### Project Structure

```
oximeter-reader/
├── src/oximeter_reader/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # Main entry point and CLI
│   ├── camera.py            # Camera interface
│   ├── text_detector.py     # OCR and text detection
│   ├── config_manager.py    # Configuration management
│   └── configurator.py      # Interactive configuration
├── pyproject.toml           # Poetry configuration
├── config.example.yaml      # Example configuration
└── README.md               # This file
```

### Running Tests

```bash
# Install development dependencies
poetry install --with dev

# Run tests
poetry run pytest

# Run linting
poetry run flake8 src/
poetry run black src/
```

### Building

```bash
# Build package
poetry build

# Install locally
pip install dist/oximeter_reader-*.whl
```

## Troubleshooting

### Camera Issues

**Camera not detected:**
```bash
# List available cameras
ls /dev/video*

# Test camera with OpenCV
python3 -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

**Permission issues on Linux:**
```bash
# Add user to video group
sudo usermod -a -G video $USER
# Log out and back in
```

### Tesseract Issues

**Tesseract not found:**
```bash
# Check installation
tesseract --version

# Find Tesseract path
which tesseract
```

**Poor OCR accuracy:**
- Ensure good lighting on the oximeter display
- Adjust camera focus and position
- Try different Tesseract configurations in config.yaml
- Enable debug images to see preprocessed images

### Raspberry Pi Specific

**Performance optimization:**
```bash
# Increase GPU memory split
sudo raspi-config
# Advanced Options > Memory Split > 128

# Disable unnecessary services
sudo systemctl disable bluetooth
sudo systemctl disable wifi-powersave
```

**Camera module setup:**
```bash
# Enable camera interface
sudo raspi-config
# Interface Options > Camera > Enable

# Test camera
raspistill -o test.jpg
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Run linting and tests
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- OpenCV for computer vision capabilities
- Tesseract OCR for text recognition
- Poetry for dependency management
- Click for CLI interface
