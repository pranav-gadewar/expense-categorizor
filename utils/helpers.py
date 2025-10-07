import os
import datetime

def save_uploaded_file(upload, upload_folder='uploads'):
    """
    Save uploaded file with timestamp to avoid overwriting.
    Returns the saved file path.
    """
    os.makedirs(upload_folder, exist_ok=True)
    filename = upload.filename
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(upload_folder, safe_filename)
    upload.save(file_path)
    return file_path

def delete_file(file_path):
    """
    Delete file safely after processing.
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Error deleting file: {e}")

def format_currency(value):
    """
    Format numbers as INR currency (₹).
    Example: 1500 → ₹1,500
    """
    try:
        return f"₹{int(value):,}"
    except:
        return value
