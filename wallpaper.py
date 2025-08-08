import requests  # type: ignore
import ctypes
import os
import time
import tkinter as tk
from tkinter import messagebox
import threading
import platform
import subprocess

# Load API key from environment variable for security
access_key = os.getenv("UNSPLASH_ACCESS_KEY", "1WtnA9lNnmcwNyISfRS33cDJ1bdawTfeN-U7jXJs9BE")
url = f"https://api.unsplash.com/photos/random?client_id={access_key}&orientation=landscape"

root = tk.Tk()
stop_flag = False
wallpaper_thread = None

def ensure_directory():
    """Create the downloaded_wallpapers directory if it doesn't exist."""
    directory = os.path.join(os.getcwd(), "downloaded_wallpapers")
    if not os.path.exists(directory):
        os.makedirs(directory)
    return directory

def download_wallpaper(url):
    """Download a random wallpaper from Unsplash."""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "urls" not in data or "full" not in data["urls"]:
                print("Error: Unexpected API response format.")
                return False
            image_url = data["urls"]["full"]
            image_data = requests.get(image_url, timeout=10).content
            file_path = os.path.join(ensure_directory(), "wallpaper.jpg")
            with open(file_path, "wb") as handler:
                handler.write(image_data)
            print("Wallpaper downloaded successfully.")
            return True
        else:
            print(f"Error fetching wallpaper: {response.status_code}")
            if response.status_code == 429:
                print("API rate limit exceeded. Try again later.")
            return False
    except requests.RequestException as e:
        print(f"Network error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

def set_wallpaper():
    """Set the downloaded image as the desktop wallpaper."""
    file_path = os.path.join(ensure_directory(), "wallpaper.jpg")
    if not os.path.exists(file_path):
        print("Wallpaper file not found.")
        return

    if platform.system() == "Windows":
        SPI_SETDESKWALLPAPER = 20
        ctypes.windll.user32.SystemParametersInfoW(SPI_SETDESKWALLPAPER, 0, file_path, 3)
        print("Wallpaper set successfully.")
    elif platform.system() == "Darwin":  # macOS
        script = f"""osascript -e 'tell application "Finder" to set desktop picture to POSIX file "{file_path}"'"""
        subprocess.run(script, shell=True)
        print("Wallpaper set successfully (macOS).")
    else:
        print("Wallpaper setting not supported on this platform.")
        return

def change_wallpaper(category, frequency):
    """Periodically change the wallpaper based on category and frequency."""
    global stop_flag
    url_with_query = f"{url}&query={category}"
    while not stop_flag:
        if download_wallpaper(url_with_query):
            set_wallpaper()
        time.sleep(frequency)

def handle_change_button():
    """Handle single wallpaper change."""
    category = category_entry.get().strip()
    if not category:
        messagebox.showerror("Error", "Please enter a category.")
        return
    if download_wallpaper(f"{url}&query={category}"):
        set_wallpaper()

def handle_start_button():
    """Start periodic wallpaper changes in a separate thread."""
    global stop_flag, wallpaper_thread
    category = category_entry.get().strip()
    if not category:
        messagebox.showerror("Error", "Please enter a category.")
        return
    try:
        frequency = int(frequency_entry.get())
        if frequency <= 0:
            raise ValueError("Frequency must be positive.")
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid positive integer for frequency.")
        return

    if wallpaper_thread and wallpaper_thread.is_alive():
        messagebox.showinfo("Info", "Wallpaper changer is already running.")
        return

    stop_flag = False
    t = time.localtime()
    current_time = time.strftime("%H:%M:%S", t)
    print(f"Started changing wallpaper every {frequency} seconds at {current_time}.")
    wallpaper_thread = threading.Thread(target=change_wallpaper, args=(category, frequency), daemon=True)
    wallpaper_thread.start()

def handle_stop_button():
    """Stop periodic wallpaper changes."""
    global stop_flag, wallpaper_thread
    stop_flag = True
    if wallpaper_thread:
        wallpaper_thread = None  # Allow thread to be garbage collected
    t = time.localtime()
    current_time = time.strftime("%H:%M:%S", t)
    print(f"Stopped changing wallpaper at {current_time}.")

def create_gui():
    """Create the Tkinter GUI."""
    global category_entry, frequency_entry
    root.title("Wallpaper Changer")
    root.geometry("400x200")

    category_label = tk.Label(root, text="Category (e.g., nature, city):")
    category_label.pack()
    category_entry = tk.Entry(root)
    category_entry.pack()

    frequency_label = tk.Label(root, text="Frequency (in seconds):")
    frequency_label.pack()
    frequency_entry = tk.Entry(root)
    frequency_entry.pack()

    change_button = tk.Button(root, text="Change Wallpaper Now", command=handle_change_button)
    change_button.pack(pady=5)

    start_button = tk.Button(root, text="Start Changing", command=handle_start_button)
    start_button.pack(pady=5)

    stop_button = tk.Button(root, text="Stop Changing", command=handle_stop_button)
    stop_button.pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    create_gui()