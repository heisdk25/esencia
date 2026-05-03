"""
File validation utilities.
"""
import os

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'pptx', 'txt', 'doc', 'png', 'jpg', 'jpeg'}

def allowed_file(filename: str) -> bool:
    """
    Check if file extension is allowed.
    
    Args:
        filename: Name of the file to check
        
    Returns:
        True if file extension is allowed, False otherwise
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_extension(filename: str) -> str:
    """
    Get file extension from filename.
    
    Args:
        filename: Name of the file
        
    Returns:
        File extension without the dot
    """
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
