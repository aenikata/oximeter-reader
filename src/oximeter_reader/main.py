"""Main entry point for the oximeter reader application."""

import click
import logging
from pathlib import Path

from .camera import CameraReader
from .text_detector import TextDetector
from .config_manager import ConfigManager
from .configurator import RegionConfigurator


def setup_logging(debug: bool = False):
    """Set up logging configuration."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


@click.command()
@click.option('--config', '-c', default='config.yaml', 
              help='Configuration file path')
@click.option('--configure', is_flag=True, 
              help='Run configuration mode to set up detection regions')
@click.option('--debug', is_flag=True, 
              help='Enable debug logging')
@click.option('--camera-index', default=0, 
              help='Camera index (default: 0)')
def main(config: str, configure: bool, debug: bool, camera_index: int):
    """Oximeter Reader - Read and detect text from pulse oximeter display."""
    setup_logging(debug)
    logger = logging.getLogger(__name__)
    
    config_path = Path(config)
    config_manager = ConfigManager(config_path)
    
    if configure:
        logger.info("Starting configuration mode...")
        configurator = RegionConfigurator(camera_index, config_manager)
        configurator.run()
        return
    
    # Normal operation mode
    logger.info("Starting oximeter reader...")
    
    # Load configuration
    if not config_path.exists():
        logger.error(f"Configuration file {config_path} not found. "
                    "Run with --configure to create one.")
        return
    
    config_data = config_manager.load_config()
    
    # Initialize components
    camera = CameraReader(camera_index)
    text_detector = TextDetector()
    
    # Check if Tesseract is available
    if not text_detector.tesseract_available:
        logger.error("Tesseract OCR is not available. Text detection will not work.")
        logger.error("Please install Tesseract OCR and try again.")
        return
    
    try:
        # Main loop
        logger.info("Starting main detection loop...")
        while True:
            # Capture frame
            frame = camera.capture_frame()
            if frame is None:
                logger.warning("Failed to capture frame")
                continue
            
            # Process each configured region
            for region_name, region_config in config_data.get('regions', {}).items():
                # Extract region from frame
                x, y, w, h = region_config['bbox']
                roi = frame[y:y+h, x:x+w]
                
                # Detect text in region
                detected_text = text_detector.detect_text(roi)
                
                if detected_text.strip():
                    logger.info(f"Region '{region_name}': {detected_text}")
                
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        camera.release()


if __name__ == '__main__':
    main()
