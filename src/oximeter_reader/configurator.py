"""Interactive configuration interface for setting up detection regions."""

import cv2
import numpy as np
import logging
from typing import List, Tuple, Optional

from .camera import CameraReader
from .config_manager import ConfigManager


class RegionConfigurator:
    """Interactive interface for configuring detection regions."""
    
    def __init__(self, camera_index: int, config_manager: ConfigManager):
        """Initialize the configurator.
        
        Args:
            camera_index: Camera index to use
            config_manager: Configuration manager instance
        """
        self.camera_index = camera_index
        self.config_manager = config_manager
        self.logger = logging.getLogger(__name__)
        
        # Drawing state
        self.drawing = False
        self.start_point = None
        self.current_rect = None
        self.regions = []
        
        # Colors for drawing
        self.colors = [
            (0, 255, 0),    # Green
            (255, 0, 0),    # Blue
            (0, 0, 255),    # Red
            (255, 255, 0),  # Cyan
            (255, 0, 255),  # Magenta
            (0, 255, 255),  # Yellow
        ]
        
        # Current frame
        self.current_frame = None
        self.display_frame = None
    
    def mouse_callback(self, event, x, y, flags, param):
        """Handle mouse events for drawing rectangles.
        
        Args:
            event: Mouse event type
            x, y: Mouse coordinates
            flags: Event flags
            param: Additional parameters
        """
        if event == cv2.EVENT_LBUTTONDOWN:
            # Start drawing
            self.drawing = True
            self.start_point = (x, y)
            self.current_rect = None
            
        elif event == cv2.EVENT_MOUSEMOVE:
            if self.drawing and self.start_point:
                # Update current rectangle
                self.current_rect = (self.start_point[0], self.start_point[1], 
                                   x - self.start_point[0], y - self.start_point[1])
                self._update_display()
                
        elif event == cv2.EVENT_LBUTTONUP:
            if self.drawing and self.start_point:
                # Finish drawing
                self.drawing = False
                end_point = (x, y)
                
                # Calculate rectangle
                x1, y1 = self.start_point
                x2, y2 = end_point
                
                # Ensure positive width and height
                rect_x = min(x1, x2)
                rect_y = min(y1, y2)
                rect_w = abs(x2 - x1)
                rect_h = abs(y2 - y1)
                
                # Only add if rectangle is large enough
                if rect_w > 10 and rect_h > 10:
                    self._add_region_interactive(rect_x, rect_y, rect_w, rect_h)
                
                self.current_rect = None
                self._update_display()
    
    def _add_region_interactive(self, x: int, y: int, w: int, h: int):
        """Add a region interactively with user input.
        
        Args:
            x, y, w, h: Rectangle coordinates and dimensions
        """
        print(f"\nNew region drawn: ({x}, {y}, {w}, {h})")
        
        # Get region name from user
        while True:
            name = input("Enter a name for this region (or 'skip' to discard): ").strip()
            if name.lower() == 'skip':
                print("Region discarded.")
                return
            if name and name not in [r['name'] for r in self.regions]:
                break
            if not name:
                print("Name cannot be empty.")
            else:
                print(f"Name '{name}' already exists. Please choose a different name.")
        
        # Get description
        description = input("Enter a description (optional): ").strip()
        
        # Add to regions list
        color = self.colors[len(self.regions) % len(self.colors)]
        region = {
            'name': name,
            'bbox': (x, y, w, h),
            'description': description,
            'color': color
        }
        
        self.regions.append(region)
        print(f"Region '{name}' added successfully!")
    
    def _update_display(self):
        """Update the display with current regions and drawing state."""
        if self.current_frame is None:
            return
        
        # Copy current frame
        self.display_frame = self.current_frame.copy()
        
        # Draw existing regions
        for i, region in enumerate(self.regions):
            x, y, w, h = region['bbox']
            color = region['color']
            
            # Draw rectangle
            cv2.rectangle(self.display_frame, (x, y), (x + w, y + h), color, 2)
            
            # Draw label
            label = region['name']
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            cv2.rectangle(self.display_frame, (x, y - label_size[1] - 10), 
                         (x + label_size[0], y), color, -1)
            cv2.putText(self.display_frame, label, (x, y - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw current rectangle being drawn
        if self.current_rect and self.drawing:
            x, y, w, h = self.current_rect
            if w > 0 and h > 0:
                cv2.rectangle(self.display_frame, (x, y), (x + w, y + h), (255, 255, 255), 2)
        
        # Add instructions
        instructions = [
            "Instructions:",
            "- Click and drag to draw regions",
            "- Press 's' to save configuration",
            "- Press 'r' to reset all regions",
            "- Press 'q' to quit without saving",
            "- Press ESC to quit and save"
        ]
        
        for i, instruction in enumerate(instructions):
            y_pos = 30 + i * 25
            cv2.putText(self.display_frame, instruction, (10, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Show current regions count
        region_count = f"Regions: {len(self.regions)}"
        cv2.putText(self.display_frame, region_count, (10, self.display_frame.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    
    def _save_configuration(self):
        """Save the current regions to configuration file."""
        if not self.regions:
            print("No regions to save.")
            return
        
        print(f"\nSaving {len(self.regions)} regions to configuration...")
        
        # Load existing config or create new one
        try:
            config = self.config_manager.load_config()
        except:
            config = self.config_manager.default_config.copy()
        
        # Clear existing regions
        config['regions'] = {}
        
        # Add new regions
        for region in self.regions:
            config['regions'][region['name']] = {
                'bbox': list(region['bbox']),
                'description': region['description'],
                'enabled': True
            }
        
        # Save configuration
        self.config_manager.save_config(config)
        print("Configuration saved successfully!")
    
    def _reset_regions(self):
        """Reset all regions."""
        self.regions.clear()
        print("All regions cleared.")
        self._update_display()
    
    def run(self):
        """Run the interactive configuration interface."""
        print("Starting region configuration...")
        print("Make sure your oximeter is visible and positioned correctly.")
        input("Press Enter to continue...")
        
        # Initialize camera
        try:
            camera = CameraReader(self.camera_index)
        except Exception as e:
            self.logger.error(f"Failed to initialize camera: {e}")
            print(f"Error: Could not initialize camera {self.camera_index}")
            return
        
        # Create window and set mouse callback
        window_name = "Oximeter Region Configuration"
        cv2.namedWindow(window_name, cv2.WINDOW_AUTOSIZE)
        cv2.setMouseCallback(window_name, self.mouse_callback)
        
        print(f"\nConfiguration window opened. Camera resolution: {camera.get_frame_size()}")
        print("Draw rectangles around the areas where text should be detected.")
        
        try:
            while True:
                # Capture frame
                frame = camera.capture_frame()
                if frame is None:
                    print("Failed to capture frame")
                    break
                
                self.current_frame = frame
                self._update_display()
                
                # Show frame
                cv2.imshow(window_name, self.display_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    # Quit without saving
                    print("\nQuitting without saving...")
                    break
                elif key == 27:  # ESC key
                    # Save and quit
                    self._save_configuration()
                    break
                elif key == ord('s'):
                    # Save configuration
                    self._save_configuration()
                elif key == ord('r'):
                    # Reset regions
                    self._reset_regions()
                
        except KeyboardInterrupt:
            print("\nConfiguration interrupted.")
        
        finally:
            camera.release()
            cv2.destroyAllWindows()
            
        print("Configuration complete.")
