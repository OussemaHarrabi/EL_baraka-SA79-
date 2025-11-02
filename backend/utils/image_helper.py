"""
Image Helper - Support Multiple Image Formats
Provides fallback for SVG, PNG, JPG, WebP, GIF
"""

from typing import Dict, List, Optional

# Supported image formats in order of preference
SUPPORTED_FORMATS = ["png", "jpg", "jpeg", "webp", "gif", "svg"]

# Default format to use
DEFAULT_FORMAT = "png"


def get_image_path(
    icon_name: str,
    preferred_format: str = DEFAULT_FORMAT,
    base_path: str = "/assets/icons"
) -> Dict[str, str]:
    """
    Get image path with format fallback
    
    Args:
        icon_name: Name of icon without extension (e.g., "plant_happy")
        preferred_format: Preferred format (default: png)
        base_path: Base path for images
    
    Returns:
        Dict with image info:
        {
            "url": "/assets/icons/plant_happy.png",
            "format": "png",
            "alt": "plant_happy"
        }
    """
    # Ensure format is supported
    if preferred_format not in SUPPORTED_FORMATS:
        preferred_format = DEFAULT_FORMAT
    
    return {
        "url": f"{base_path}/{icon_name}.{preferred_format}",
        "format": preferred_format,
        "alt": icon_name,
        # Provide fallback URLs
        "fallbacks": [
            f"{base_path}/{icon_name}.{fmt}" 
            for fmt in SUPPORTED_FORMATS 
            if fmt != preferred_format
        ]
    }


def create_icon_object(
    name: str,
    file_name: Optional[str] = None,
    size: str = "medium",
    animation: Optional[str] = None,
    format: str = DEFAULT_FORMAT
) -> Dict:
    """
    Create icon object with multiple format support
    
    Args:
        name: Icon name/identifier
        file_name: Filename without extension (defaults to name)
        size: Icon size (small, medium, large)
        animation: Optional animation (spin, bounce, pulse)
        format: Image format (png, jpg, svg, etc.)
    
    Returns:
        Icon object with all necessary info
    """
    if not file_name:
        file_name = name
    
    # Remove extension if provided
    if "." in file_name:
        file_name = file_name.rsplit(".", 1)[0]
    
    image_info = get_image_path(file_name, format)
    
    return {
        "name": name,
        "url": image_info["url"],
        "format": image_info["format"],
        "alt": image_info["alt"],
        "size": size,
        "animation": animation,
        "fallbacks": image_info["fallbacks"]
    }


# Icon mappings with format flexibility
ICON_LIBRARY = {
    # Soil/Plant icons
    "plant_wilting": ["plant_wilting", "plant_dry", "plant_sad"],
    "plant_thirsty": ["plant_thirsty", "plant_needs_water", "plant_drooping"],
    "plant_happy": ["plant_happy", "plant_healthy", "plant_growing"],
    "plant_drowning": ["plant_drowning", "plant_overwatered", "plant_wet"],
    "plant_growing": ["plant_growing", "plant_sprouting", "seedling"],
    
    # Weather icons
    "sun_extreme": ["sun_hot", "sun_extreme", "sun_strong", "sun"],
    "sun_strong": ["sun_strong", "sun_bright", "sun"],
    "sun_mild": ["sun_mild", "sun_gentle", "sun_light", "sun"],
    "cloud_rain": ["cloud_rain", "rain", "rainy", "weather_rain"],
    
    # Emotion/Face icons
    "face_urgent": ["face_urgent", "face_worried", "emoji_worried", "worried"],
    "face_concerned": ["face_concerned", "face_thinking", "emoji_thinking", "thinking"],
    "face_happy": ["face_happy", "face_smile", "emoji_happy", "happy"],
    "face_worried": ["face_worried", "face_sad", "emoji_sad", "sad"],
    "face_neutral": ["face_neutral", "face_normal", "emoji_neutral", "neutral"],
    
    # Status icons
    "checkmark": ["checkmark", "check", "tick", "success", "ok"],
    "checkmark_large": ["checkmark_large", "check_big", "success_large"],
    "alert": ["alert", "warning", "caution", "exclamation"],
    "warning": ["warning", "alert", "caution"],
    
    # Water/Irrigation icons
    "water_drops": ["water_drops", "droplets", "water", "drops"],
    "pump_working": ["pump_on", "pump_active", "pump_working", "pump"],
    "pump_idle": ["pump_off", "pump_idle", "pump_stopped", "pump"],
    
    # Money/Savings icons
    "coins_water": ["coins_water", "money_saved", "savings", "coins"],
    "money_saved": ["money_saved", "savings", "piggy_bank", "coins"],
}


def get_icon_with_fallback(
    icon_key: str,
    format: str = DEFAULT_FORMAT,
    size: str = "medium",
    animation: Optional[str] = None
) -> Dict:
    """
    Get icon with automatic fallback to alternatives
    
    Args:
        icon_key: Icon key from ICON_LIBRARY
        format: Preferred image format
        size: Icon size
        animation: Optional animation
    
    Returns:
        Icon object with fallback options
    """
    # Get fallback names for this icon
    fallback_names = ICON_LIBRARY.get(icon_key, [icon_key])
    primary_name = fallback_names[0] if fallback_names else icon_key
    
    icon = create_icon_object(
        name=icon_key,
        file_name=primary_name,
        size=size,
        animation=animation,
        format=format
    )
    
    # Add alternative icon names as additional fallbacks
    icon["alternative_icons"] = fallback_names[1:] if len(fallback_names) > 1 else []
    
    return icon


# Quick access functions for common formats
def get_png_icon(name: str, size: str = "medium") -> Dict:
    """Get icon as PNG"""
    return get_icon_with_fallback(name, format="png", size=size)


def get_jpg_icon(name: str, size: str = "medium") -> Dict:
    """Get icon as JPG"""
    return get_icon_with_fallback(name, format="jpg", size=size)


def get_webp_icon(name: str, size: str = "medium") -> Dict:
    """Get icon as WebP (modern, smaller size)"""
    return get_icon_with_fallback(name, format="webp", size=size)


def get_svg_icon(name: str, size: str = "medium") -> Dict:
    """Get icon as SVG (vector, scalable)"""
    return get_icon_with_fallback(name, format="svg", size=size)


# Emoji fallbacks for when images don't load
EMOJI_FALLBACKS = {
    "plant_wilting": "🥀",
    "plant_thirsty": "🌱",
    "plant_happy": "🌿",
    "plant_drowning": "💧🌱",
    "plant_growing": "🌾",
    "sun_extreme": "☀️",
    "sun_strong": "🌞",
    "sun_mild": "🌤️",
    "cloud_rain": "🌧️",
    "face_urgent": "😰",
    "face_concerned": "🤔",
    "face_happy": "😊",
    "face_worried": "😟",
    "face_neutral": "😐",
    "checkmark": "✅",
    "alert": "⚠️",
    "warning": "⚠️",
    "water_drops": "💧",
    "pump_working": "🚿",
    "pump_idle": "🚰",
    "coins_water": "💰",
    "money_saved": "💰",
}


def get_emoji_fallback(icon_key: str) -> str:
    """Get emoji fallback for icon"""
    return EMOJI_FALLBACKS.get(icon_key, "📷")
