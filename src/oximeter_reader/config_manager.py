"""Configuration manager for handling application settings."""

import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages application configuration using YAML files."""
    
    def __init__(self, config_path: Path):
        """Initialize configuration manager.
        
        Args:
            config_path: Path to the configuration file
        """
        self.config_path = config_path
        self.logger = logging.getLogger(__name__)
        
        # Default configuration structure
        self.default_config = {
            'camera': {
                'index': 0,
                'width': 640,
                'height': 480,
                'fps': 30
            },
            'ocr': {
                'tesseract_config': '--oem 3 --psm 8 -c tessedit_char_whitelist=0123456789.%SpO2BPM',
                'preprocess': True,
                'confidence_threshold': 50
            },
            'regions': {},
            'output': {
                'log_detections': True,
                'save_debug_images': False,
                'debug_image_path': 'debug_images'
            }
        }
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file.
        
        Returns:
            Configuration dictionary
        """
        try:
            if not self.config_path.exists():
                self.logger.warning(f"Config file {self.config_path} not found, using defaults")
                return self.default_config.copy()
            
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            # Merge with defaults to ensure all keys exist
            merged_config = self._merge_configs(self.default_config, config or {})
            
            self.logger.info(f"Configuration loaded from {self.config_path}")
            return merged_config
            
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            self.logger.info("Using default configuration")
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any]):
        """Save configuration to file.
        
        Args:
            config: Configuration dictionary to save
        """
        try:
            # Ensure parent directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False, indent=2)
            
            self.logger.info(f"Configuration saved to {self.config_path}")
            
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")
            raise
    
    def add_region(self, name: str, bbox: tuple[int, int, int, int], description: str = ""):
        """Add a new detection region to the configuration.
        
        Args:
            name: Name of the region
            bbox: Bounding box as (x, y, width, height)
            description: Optional description of the region
        """
        config = self.load_config()
        
        config['regions'][name] = {
            'bbox': list(bbox),
            'description': description,
            'enabled': True
        }
        
        self.save_config(config)
        self.logger.info(f"Added region '{name}' with bbox {bbox}")
    
    def remove_region(self, name: str):
        """Remove a detection region from the configuration.
        
        Args:
            name: Name of the region to remove
        """
        config = self.load_config()
        
        if name in config['regions']:
            del config['regions'][name]
            self.save_config(config)
            self.logger.info(f"Removed region '{name}'")
        else:
            self.logger.warning(f"Region '{name}' not found")
    
    def update_region(self, name: str, bbox: Optional[tuple[int, int, int, int]] = None, 
                     description: Optional[str] = None, enabled: Optional[bool] = None):
        """Update an existing detection region.
        
        Args:
            name: Name of the region to update
            bbox: New bounding box (optional)
            description: New description (optional)
            enabled: Enable/disable the region (optional)
        """
        config = self.load_config()
        
        if name not in config['regions']:
            self.logger.error(f"Region '{name}' not found")
            return
        
        region = config['regions'][name]
        
        if bbox is not None:
            region['bbox'] = list(bbox)
        if description is not None:
            region['description'] = description
        if enabled is not None:
            region['enabled'] = enabled
        
        self.save_config(config)
        self.logger.info(f"Updated region '{name}'")
    
    def get_regions(self) -> Dict[str, Dict[str, Any]]:
        """Get all configured regions.
        
        Returns:
            Dictionary of region configurations
        """
        config = self.load_config()
        return config.get('regions', {})
    
    def get_enabled_regions(self) -> Dict[str, Dict[str, Any]]:
        """Get only enabled regions.
        
        Returns:
            Dictionary of enabled region configurations
        """
        regions = self.get_regions()
        return {name: region for name, region in regions.items() 
                if region.get('enabled', True)}
    
    def _merge_configs(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively merge user config with default config.
        
        Args:
            default: Default configuration
            user: User configuration
            
        Returns:
            Merged configuration
        """
        result = default.copy()
        
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def create_default_config(self):
        """Create a default configuration file."""
        self.save_config(self.default_config)
        self.logger.info("Created default configuration file")
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration structure.
        
        Args:
            config: Configuration to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required top-level keys
            required_keys = ['camera', 'ocr', 'regions', 'output']
            for key in required_keys:
                if key not in config:
                    self.logger.error(f"Missing required config key: {key}")
                    return False
            
            # Validate regions
            for name, region in config['regions'].items():
                if 'bbox' not in region:
                    self.logger.error(f"Region '{name}' missing bbox")
                    return False
                
                bbox = region['bbox']
                if not isinstance(bbox, list) or len(bbox) != 4:
                    self.logger.error(f"Region '{name}' bbox must be [x, y, w, h]")
                    return False
                
                if not all(isinstance(x, int) and x >= 0 for x in bbox):
                    self.logger.error(f"Region '{name}' bbox values must be non-negative integers")
                    return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Config validation error: {e}")
            return False
