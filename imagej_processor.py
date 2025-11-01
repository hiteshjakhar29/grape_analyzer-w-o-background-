"""
Core Image Processing Engine
Implements ImageJ-equivalent algorithms using OpenCV and scikit-image
"""

import cv2
import numpy as np
from skimage import measure, morphology, color
from scipy import ndimage
from typing import Tuple, List, Dict, Optional
import warnings
warnings.filterwarnings('ignore')


class ImageJProcessor:
    """
    Image processing engine that replicates ImageJ functionality
    Uses Python libraries but follows ImageJ methodology exactly
    """
    
    def __init__(self, image_path: str):
        """
        Initialize processor with an image
        
        Args:
            image_path: Path to input image
        """
        self.image_path = image_path
        self.original = cv2.imread(image_path)
        
        if self.original is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        self.height, self.width = self.original.shape[:2]
        print(f"✓ Image loaded: {self.width}x{self.height}")
        
        # Processing stages (like ImageJ windows)
        self.no_grid = None
        self.thresholded = None
        self.binary = None
        self.cleaned = None
        self.labeled = None
        
    def remove_grid_lines(self, hue_range: Tuple[int, int] = (90, 130),
                          sat_range: Tuple[int, int] = (50, 255),
                          val_range: Tuple[int, int] = (50, 255)) -> np.ndarray:
        """
        Remove grid lines from image (ImageJ: Inpaint)
        
        Args:
            hue_range: HSV hue range for grid color
            sat_range: HSV saturation range
            val_range: HSV value/brightness range
        
        Returns:
            Image with grid lines removed
        """
        print("  → Removing grid lines...")
        
        # Validate ranges
        if hue_range[0] > hue_range[1]:
            raise ValueError(f"Invalid hue range: min ({hue_range[0]}) > max ({hue_range[1]})")
        if sat_range[0] > sat_range[1]:
            raise ValueError(f"Invalid saturation range: min ({sat_range[0]}) > max ({sat_range[1]})")
        if val_range[0] > val_range[1]:
            raise ValueError(f"Invalid value range: min ({val_range[0]}) > max ({val_range[1]})")
        
        # Convert to HSV
        hsv = cv2.cvtColor(self.original, cv2.COLOR_BGR2HSV)
        
        # Create mask for grid lines
        lower = np.array([hue_range[0], sat_range[0], val_range[0]])
        upper = np.array([hue_range[1], sat_range[1], val_range[1]])
        grid_mask = cv2.inRange(hsv, lower, upper)
        
        # Dilate mask slightly to ensure complete removal
        kernel = np.ones((3, 3), np.uint8)
        grid_mask = cv2.dilate(grid_mask, kernel, iterations=1)
        
        # Inpaint to remove grid lines
        self.no_grid = cv2.inpaint(self.original, grid_mask, 3, cv2.INPAINT_TELEA)
        
        return self.no_grid
    
    def color_threshold(self, hue_range: Tuple[int, int] = (35, 85),
                       sat_range: Tuple[int, int] = (30, 255),
                       val_range: Tuple[int, int] = (50, 255)) -> np.ndarray:
        """
        Apply color thresholding (ImageJ: Image → Adjust → Color Threshold)
        
        Args:
            hue_range: HSV hue range (0-180 in OpenCV)
            sat_range: HSV saturation range (0-255)
            val_range: HSV value range (0-255)
        
        Returns:
            Binary mask of thresholded regions
        """
        print("  → Applying color threshold...")
        
        # Validate ranges
        if hue_range[0] > hue_range[1]:
            raise ValueError(f"Invalid hue range: min ({hue_range[0]}) > max ({hue_range[1]})")
        if sat_range[0] > sat_range[1]:
            raise ValueError(f"Invalid saturation range: min ({sat_range[0]}) > max ({sat_range[1]})")
        if val_range[0] > val_range[1]:
            raise ValueError(f"Invalid value range: min ({val_range[0]}) > max ({val_range[1]})")
        
        # Use no_grid image if available, otherwise original
        source = self.no_grid if self.no_grid is not None else self.original
        
        # Convert to HSV
        hsv = cv2.cvtColor(source, cv2.COLOR_BGR2HSV)
        
        # Create mask within HSV ranges
        lower = np.array([hue_range[0], sat_range[0], val_range[0]])
        upper = np.array([hue_range[1], sat_range[1], val_range[1]])
        
        self.thresholded = cv2.inRange(hsv, lower, upper)
        
        return self.thresholded
    
    def make_binary(self) -> np.ndarray:
        """
        Convert to binary image (ImageJ: Process → Binary → Make Binary)
        
        Returns:
            Binary image (0 or 255)
        """
        print("  → Making binary...")
        
        if self.thresholded is None:
            raise ValueError("Must apply color threshold first")
        
        # Already binary from color threshold, but ensure 0/255 values
        _, self.binary = cv2.threshold(self.thresholded, 127, 255, cv2.THRESH_BINARY)
        
        return self.binary
    
    def remove_outliers(self, radius: int = 2, threshold: float = 50) -> np.ndarray:
        """
        Remove noise/outliers (ImageJ: Process → Noise → Remove Outliers)
        
        Args:
            radius: Radius for outlier detection (pixels)
            threshold: Difference threshold
        
        Returns:
            Cleaned binary image
        """
        print(f"  → Removing outliers (radius={radius})...")
        
        if self.binary is None:
            raise ValueError("Must create binary image first")
        
        # Morphological opening to remove small specs
        kernel = np.ones((radius*2+1, radius*2+1), np.uint8)
        self.cleaned = cv2.morphologyEx(self.binary, cv2.MORPH_OPEN, kernel)
        
        # Also remove small connected components
        # Similar to ImageJ's "Remove Outliers" with dark outliers
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            self.cleaned, connectivity=8
        )
        
        # Calculate minimum area to keep (based on radius)
        min_area = np.pi * radius**2
        
        # Create new image keeping only large components
        cleaned = np.zeros_like(self.cleaned)
        for i in range(1, num_labels):  # Skip background (0)
            if stats[i, cv2.CC_STAT_AREA] >= min_area:
                cleaned[labels == i] = 255
        
        self.cleaned = cleaned
        return self.cleaned
    
    def morphological_cleanup(self, kernel_size: int = 3) -> np.ndarray:
        """
        Additional morphological operations for cleanup
        
        Args:
            kernel_size: Size of morphological kernel
        
        Returns:
            Further cleaned binary image
        """
        print("  → Morphological cleanup...")
        
        image = self.cleaned if self.cleaned is not None else self.binary
        if image is None:
            raise ValueError("No binary image available")
        
        kernel = np.ones((kernel_size, kernel_size), np.uint8)
        
        # Closing to fill small holes
        closed = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
        
        # Opening to smooth boundaries
        opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel)
        
        self.cleaned = opened
        return self.cleaned
    
    def analyze_particles(self, min_area: int = 1000, max_area: int = 1000000,
                         min_circularity: float = 0.3, max_circularity: float = 1.0,
                         exclude_edge: bool = True) -> Tuple[np.ndarray, List[Dict]]:
        """
        Analyze particles (ImageJ: Analyze → Analyze Particles)
        
        Args:
            min_area: Minimum particle area (pixels)
            max_area: Maximum particle area (pixels)
            min_circularity: Minimum circularity (0-1)
            max_circularity: Maximum circularity (0-1)
            exclude_edge: Exclude particles touching image edges
        
        Returns:
            Tuple of (labeled image, list of particle properties)
        """
        print("  → Analyzing particles...")
        
        image = self.cleaned if self.cleaned is not None else self.binary
        if image is None:
            raise ValueError("No binary image available - run make_binary() first")
        
        # Label connected components (like ImageJ)
        # Make a copy to avoid modifying the source
        self.labeled = measure.label(image.copy(), connectivity=2)
        
        # Get region properties
        regions = measure.regionprops(self.labeled)
        
        particles = []
        valid_label = 1
        new_labeled = np.zeros_like(self.labeled)
        
        for region in regions:
            # Calculate circularity (4π × Area / Perimeter²)
            if region.perimeter == 0:
                circularity = 0
            else:
                circularity = 4 * np.pi * region.area / (region.perimeter ** 2)
            
            # Check if particle meets criteria
            if not (min_area <= region.area <= max_area):
                continue
            
            if not (min_circularity <= circularity <= max_circularity):
                continue
            
            # Check if touching edge
            if exclude_edge:
                minr, minc, maxr, maxc = region.bbox
                if minr == 0 or minc == 0 or maxr == self.height or maxc == self.width:
                    continue
            
            # Valid particle - keep it
            new_labeled[self.labeled == region.label] = valid_label
            
            # Store properties
            particles.append({
                'label': valid_label,
                'area': region.area,
                'perimeter': region.perimeter,
                'circularity': circularity,
                'centroid': region.centroid,
                'bbox': region.bbox,
                'major_axis': region.major_axis_length,
                'minor_axis': region.minor_axis_length,
                'eccentricity': region.eccentricity,
                'solidity': region.solidity,
                'orientation': region.orientation
            })
            
            valid_label += 1
        
        self.labeled = new_labeled
        print(f"  ✓ Detected {len(particles)} particles")
        
        return self.labeled, particles
    
    def extract_color_measurements(self, particles: List[Dict]) -> List[Dict]:
        """
        Extract color measurements for each particle (ImageJ: Set Measurements)
        
        Args:
            particles: List of particle properties from analyze_particles
        
        Returns:
            List of particles with added color measurements
        """
        print("  → Extracting color measurements...")
        
        if self.labeled is None:
            raise ValueError("Must analyze particles first")
        
        source = self.no_grid if self.no_grid is not None else self.original
        
        # Convert to different color spaces
        rgb = source
        hsv = cv2.cvtColor(source, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(source, cv2.COLOR_BGR2LAB)
        
        for particle in particles:
            label = particle['label']
            mask = (self.labeled == label).astype(np.uint8)
            
            # Extract RGB statistics
            for i, channel_name in enumerate(['Blue', 'Green', 'Red']):
                channel = rgb[:, :, i][mask > 0]
                particle[f'{channel_name}_mean'] = float(np.mean(channel))
                particle[f'{channel_name}_std'] = float(np.std(channel))
                particle[f'{channel_name}_min'] = float(np.min(channel))
                particle[f'{channel_name}_max'] = float(np.max(channel))
                particle[f'{channel_name}_mode'] = float(np.median(channel))  # Approximation
            
            # Extract HSV statistics
            for i, channel_name in enumerate(['Hue', 'Saturation', 'Brightness']):
                channel = hsv[:, :, i][mask > 0]
                particle[f'{channel_name}_mean'] = float(np.mean(channel))
                particle[f'{channel_name}_std'] = float(np.std(channel))
                particle[f'{channel_name}_min'] = float(np.min(channel))
                particle[f'{channel_name}_max'] = float(np.max(channel))
                particle[f'{channel_name}_mode'] = float(np.median(channel))
            
            # Extract Lab statistics (convert from OpenCV Lab to CIE Lab)
            for i, channel_name in enumerate(['L*', 'a*', 'b*']):
                channel = lab[:, :, i][mask > 0]
                # OpenCV Lab: L*:0-255, a*:0-255, b*:0-255
                # CIE Lab: L*:0-100, a*:-128 to 127, b*:-128 to 127
                if channel_name == 'L*':
                    channel = channel * 100.0 / 255.0
                elif channel_name == 'a*':
                    channel = channel - 128.0
                elif channel_name == 'b*':
                    channel = channel - 128.0
                
                particle[f'{channel_name}_mean'] = float(np.mean(channel))
                particle[f'{channel_name}_std'] = float(np.std(channel))
                particle[f'{channel_name}_min'] = float(np.min(channel))
                particle[f'{channel_name}_max'] = float(np.max(channel))
                particle[f'{channel_name}_mode'] = float(np.median(channel))
        
        return particles
    
    def get_processing_stages(self) -> Dict[str, np.ndarray]:
        """
        Get all processing stage images (like ImageJ windows)
        
        Returns:
            Dictionary of stage name to image
        """
        stages = {
            '1_original': self.original,
        }
        
        if self.no_grid is not None:
            stages['2_no_grid'] = self.no_grid
        if self.thresholded is not None:
            stages['3_thresholded'] = self.thresholded
        if self.binary is not None:
            stages['4_binary'] = self.binary
        if self.cleaned is not None:
            stages['5_cleaned'] = self.cleaned
        if self.labeled is not None:
            # Create colored label image for visualization
            colored_labels = color.label2rgb(self.labeled, bg_label=0)
            stages['6_detected'] = (colored_labels * 255).astype(np.uint8)
        
        return stages


if __name__ == "__main__":
    # Test processor
    print("ImageJ Processor Test")
    print("="*60)
