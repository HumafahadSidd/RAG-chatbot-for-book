import os
import hashlib
from pathlib import Path
from typing import BinaryIO
from mimetypes import guess_type
import tempfile


def get_file_info(file_path: str) -> dict:
    """
    Get information about a file including size, MIME type, and checksum
    """
    stat = os.stat(file_path)
    mime_type, _ = guess_type(file_path)
    
    # Calculate MD5 checksum
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    
    return {
        "size": stat.st_size,
        "mime_type": mime_type or "application/octet-stream",
        "checksum": hash_md5.hexdigest(),
        "extension": Path(file_path).suffix.lower()
    }


def validate_file_size(file_path: str, max_size: int) -> bool:
    """
    Validate that a file is within the allowed size limit
    """
    file_info = get_file_info(file_path)
    return file_info["size"] <= max_size


def create_temp_file(data: bytes, prefix: str = "", suffix: str = "") -> str:
    """
    Create a temporary file with the given data
    """
    with tempfile.NamedTemporaryFile(delete=False, prefix=prefix, suffix=suffix) as tmp:
        tmp.write(data)
        return tmp.name


def safe_delete_file(file_path: str) -> bool:
    """
    Safely delete a file, handling potential errors
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception:
        # Log the error but don't crash
        return False


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename to prevent path traversal attacks
    """
    # Remove any path separators
    sanitized = filename.replace("/", "_").replace("\\", "_")
    # Only allow alphanumeric, dots, hyphens, and underscores
    sanitized = "".join(c for c in sanitized if c.isalnum() or c in "._- ")
    return sanitized.strip()