"""
Image processing utilities for PhishGuard
"""
import base64
import io
from pathlib import Path
from typing import Tuple, Optional

from PIL import Image

from config.settings import settings


def validate_image_format(file_path: str) -> bool:
    """
    Validate if image format is supported
    
    Args:
        file_path: Path to image file
        
    Returns:
        True if format is supported, False otherwise
    """
    try:
        path = Path(file_path)
        extension = path.suffix.lower().lstrip('.')
        return extension in settings.SUPPORTED_IMAGE_FORMATS
    except Exception:
        return False


def validate_image_size(file_path: str, max_size_mb: Optional[int] = None) -> bool:
    """
    Validate if image size is within acceptable limits
    
    Args:
        file_path: Path to image file
        max_size_mb: Maximum allowed size in MB (defaults to settings)
        
    Returns:
        True if size is acceptable, False otherwise
    """
    try:
        max_size = max_size_mb or settings.MAX_IMAGE_SIZE_MB
        path = Path(file_path)
        size_mb = path.stat().st_size / (1024 * 1024)
        return size_mb <= max_size
    except Exception:
        return False


def get_image_info(file_path: str) -> dict:
    """
    Get image metadata information
    
    Args:
        file_path: Path to image file
        
    Returns:
        Dictionary with image information (format, size, dimensions)
    """
    try:
        path = Path(file_path)
        img = Image.open(path)
        
        return {
            "format": img.format,
            "mode": img.mode,
            "width": img.width,
            "height": img.height,
            "size_bytes": path.stat().st_size,
            "size_mb": round(path.stat().st_size / (1024 * 1024), 2)
        }
    except Exception as e:
        return {"error": str(e)}


def optimize_image(file_path: str, max_dimension: int = 2048, 
                   quality: int = 85) -> bytes:
    """
    Optimize image for processing (resize and compress if needed)
    
    Args:
        file_path: Path to image file
        max_dimension: Maximum width or height in pixels
        quality: JPEG quality (1-100)
        
    Returns:
        Optimized image as bytes
        
    Raises:
        Exception: If image processing fails
    """
    try:
        img = Image.open(file_path)
        
        # Convert RGBA to RGB if necessary
        if img.mode == 'RGBA':
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize if dimensions exceed maximum
        if img.width > max_dimension or img.height > max_dimension:
            img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
        
        # Save to bytes
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        return output.getvalue()
        
    except Exception as e:
        raise Exception(f"Image optimization failed: {e}")


def image_to_base64(file_path: str, optimize: bool = True) -> str:
    """
    Convert image to base64 string
    
    Args:
        file_path: Path to image file
        optimize: Whether to optimize image before encoding
        
    Returns:
        Base64 encoded image string
        
    Raises:
        Exception: If encoding fails
    """
    try:
        if optimize:
            image_bytes = optimize_image(file_path)
            return base64.b64encode(image_bytes).decode('utf-8')
        else:
            with open(file_path, 'rb') as f:
                return base64.b64encode(f.read()).decode('utf-8')
    except Exception as e:
        raise Exception(f"Image encoding failed: {e}")


def save_uploaded_image(uploaded_file, save_dir: str = "temp") -> str:
    """
    Save uploaded file to temporary directory
    
    Args:
        uploaded_file: Streamlit uploaded file object
        save_dir: Directory to save file
        
    Returns:
        Path to saved file
        
    Raises:
        Exception: If save operation fails
    """
    try:
        save_path = Path(save_dir)
        save_path.mkdir(parents=True, exist_ok=True)
        
        file_path = save_path / uploaded_file.name
        
        with open(file_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        return str(file_path)
        
    except Exception as e:
        raise Exception(f"Failed to save uploaded file: {e}")

