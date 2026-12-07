import subprocess
import os
import time
import platform
from pathlib import Path

## File paths
ORIGINAL_FILE_PATH = Path(__file__).resolve().parent / 'app.py'
REPLACE_FILE_PATH = Path(__file__).resolve().parent / 'temp' / 'app.py'
os.environ['TERM'] = 'xterm-256color'

def replace_and_restart_flask(temp_file_path):
    try:
        # Replace the file
        os.replace(temp_file_path, ORIGINAL_FILE_PATH)
        print("File replaced.")
        # Restart Flask server
        print("Restarting Flask...")
        subprocess.Popen(["python", ORIGINAL_FILE_PATH])
    # Error handling
    except subprocess.CalledProcessError as e:
        print(f"An error occurred: {e}")


# Main script execution
if __name__ == "__main__":
    # Check if the replacement file exists
    if os.path.exists(REPLACE_FILE_PATH):
        replace_and_restart_flask(REPLACE_FILE_PATH)
    else:
        print("Replacement file not found. Restarting the Flask server.")
        # Restart the Flask server
        subprocess.Popen(["python", ORIGINAL_FILE_PATH])

