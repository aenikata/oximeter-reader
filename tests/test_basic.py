"""Basic tests for oximeter-reader functionality."""

import pytest
from pathlib import Path
import tempfile
import yaml

from oximeter_reader.config_manager import ConfigManager
from oximeter_reader.text_detector import TextDetector


def test_config_manager_default():
    """Test configuration manager with default config."""
    with tempfile.NamedTemporaryFile(suffix='.yaml', delete=False) as f:
        config_path = Path(f.name)
    
    try:
        config_manager = ConfigManager(config_path)
        config = config_manager.load_config()
        
        # Check required keys exist
        assert 'camera' in config
        assert 'ocr' in config
        assert 'regions' in config
        assert 'output' in config
        
        # Check camera config
        assert config['camera']['index'] == 0
        assert config['camera']['width'] == 640
        assert config['camera']['height'] == 480
        
    finally:
        if config_path.exists():
            config_path.unlink()


def test_config_manager_save_load():
    """Test saving and loading configuration."""
    with tempfile.NamedTemporaryFile(suffix='.yaml', delete=False) as f:
        config_path = Path(f.name)
    
    try:
        config_manager = ConfigManager(config_path)
        
        # Add a test region
        config_manager.add_region('test_region', (10, 20, 30, 40), 'Test description')
        
        # Load config and verify
        config = config_manager.load_config()
        assert 'test_region' in config['regions']
        
        region = config['regions']['test_region']
        assert region['bbox'] == [10, 20, 30, 40]
        assert region['description'] == 'Test description'
        assert region['enabled'] is True
        
    finally:
        if config_path.exists():
            config_path.unlink()


def test_config_validation():
    """Test configuration validation."""
    with tempfile.NamedTemporaryFile(suffix='.yaml', delete=False) as f:
        config_path = Path(f.name)
    
    try:
        config_manager = ConfigManager(config_path)
        
        # Valid config
        valid_config = config_manager.default_config.copy()
        assert config_manager.validate_config(valid_config) is True
        
        # Invalid config - missing required key
        invalid_config = valid_config.copy()
        del invalid_config['camera']
        assert config_manager.validate_config(invalid_config) is False
        
        # Invalid config - bad region bbox
        invalid_config = valid_config.copy()
        invalid_config['regions']['bad_region'] = {'bbox': [1, 2, 3]}  # Wrong length
        assert config_manager.validate_config(invalid_config) is False
        
    finally:
        if config_path.exists():
            config_path.unlink()


def test_text_detector_initialization():
    """Test text detector initialization."""
    try:
        detector = TextDetector()
        assert detector is not None
        assert detector.tesseract_config is not None
    except RuntimeError:
        # Tesseract not available in test environment
        pytest.skip("Tesseract not available")


def test_text_detector_clean_text():
    """Test text cleaning functionality."""
    try:
        detector = TextDetector()
        
        # Test basic cleaning
        dirty_text = "  98  %  SpO2  "
        clean_text = detector._clean_text(dirty_text)
        assert clean_text == "98 % Sp02"  # Note: O->0 replacement
        
        # Test artifact removal
        dirty_text = "9|8 O2"
        clean_text = detector._clean_text(dirty_text)
        assert clean_text == "918 02"
        
    except RuntimeError:
        # Tesseract not available in test environment
        pytest.skip("Tesseract not available")


def test_import_modules():
    """Test that all modules can be imported."""
    import oximeter_reader
    from oximeter_reader import main
    from oximeter_reader.camera import CameraReader
    from oximeter_reader.text_detector import TextDetector
    from oximeter_reader.config_manager import ConfigManager
    from oximeter_reader.configurator import RegionConfigurator
    
    assert oximeter_reader.__version__ == "0.1.0"


if __name__ == '__main__':
    pytest.main([__file__])
