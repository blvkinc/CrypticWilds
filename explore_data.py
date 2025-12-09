import json
import os
from collections import Counter

# --- CONFIGURATION ---
# The path to the JSON file
JSON_FILE = r"C:\Users\Blvk Inc\Desktop\Cryptic\FileCarving\carved_jpg_metadata.json"
# ---------------------

def load_data():
    print(f"Loading data from: {JSON_FILE} ...")
    if not os.path.exists(JSON_FILE):
        print("Error: File not found. Please check the path.")
        return None
    
    # PowerShell often saves as UTF-16, so we try that if UTF-8 fails
    try:
        # First try standard UTF-8
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except UnicodeDecodeError:
        try:
            # If that fails, try UTF-16 (common for Windows PowerShell output)
            print("Notice: UTF-8 failed, trying UTF-16 encoding...")
            with open(JSON_FILE, 'r', encoding='utf-16') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading JSON with UTF-16: {e}")
            return None
    except Exception as e:
        print(f"General Error: {e}")
        return None

def get_device_name(entry):
    """Helper to combine Make and Model safely."""
    make = entry.get('Make', '').strip()
    model = entry.get('Model', '').strip()
    
    if not make and not model:
        return "Unknown Device"
    
    # Avoid "Canon Canon EOS..." redundancy
    if make in model:
        return model
    return f"{make} {model}".strip()

def explore():
    data = load_data()
    if not data: return

    print(f"\nSuccessfully loaded {len(data)} images/files.")

    # --- STEP 1: SUMMARIZE DEVICES ---
    # This counts how many times each unique device appears
    devices = [get_device_name(entry) for entry in data]
    device_counts = Counter(devices)

    print("\n" + "="*40)
    print(f" DEVICE SUMMARY (Found {len(device_counts)} unique devices)")
    print("="*40)
    print(f"{'COUNT':<8} | {'DEVICE NAME'}")
    print("-" * 40)
    
    # Sort by most common devices first
    for device, count in device_counts.most_common():
        print(f"{count:<8} | {device}")
    
    print("-" * 40)

    # --- STEP 2: INTERACTIVE FILTER ---
    while True:
        print("\nType a device name (or part of it) to see file paths.")
        print("Type 'exit' to quit.")
        query = input("Search Filter > ").strip().lower()

        if query == 'exit':
            break
        
        if not query:
            continue

        print(f"\n--- Files matching '{query}' ---")
        match_count = 0
        
        for entry in data:
            full_device_name = get_device_name(entry)
            
            # Search inside the Make/Model string
            if query in full_device_name.lower():
                print(f"[{full_device_name}] -> {entry.get('SourceFile')}")
                match_count += 1
                
                # limit output to avoid flooding console
                if match_count >= 20:
                    print(f"... and more (showing first 20 matches only).")
                    break
        
        if match_count == 0:
            print("No matches found.")

if __name__ == "__main__":
    explore()