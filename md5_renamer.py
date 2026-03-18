import hashlib
import datetime
from pathlib import Path

def get_md5_hash(file_path):
    """Calculates the MD5 checksum of a file efficiently by reading it in chunks."""
    hasher = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None

def rename_file_to_md5(file_path, is_dry_run=False, log_file=None):
    """Renames a file to its MD5 hash and logs the change."""
    file_path = Path(file_path)
    if not file_path.is_file():
        print(f"Skipping: '{file_path.name}' is not a valid file.")
        return

    md5_hash = get_md5_hash(file_path)
    if not md5_hash:
        return

    new_filename = f"{md5_hash}{file_path.suffix.lower()}"
    new_file_path = file_path.with_name(new_filename)

    if file_path == new_file_path:
        print(f"Skipped: '{file_path.name}' is already named by its MD5 hash.")
        return

    if new_file_path.exists():
        print(f"Conflict: Cannot rename '{file_path.name}' because '{new_filename}' already exists.")
        return

    # Handle the rename and the logging
    if is_dry_run:
        print(f"[DRY RUN] Would rename: '{file_path.name}' -> '{new_filename}'")
        if log_file:
            log_file.write(f"[DRY RUN] {file_path.name} -> {new_filename}\n")
    else:
        try:
            file_path.rename(new_file_path)
            print(f"Renamed: '{file_path.name}' -> '{new_filename}'")
            if log_file:
                log_file.write(f"{file_path.name} -> {new_filename}\n")
        except Exception as e:
            print(f"Error renaming {file_path.name}: {e}")

def main():
    print("--- Interactive MD5 File Renamer ---")

    # 1. Get file extension
    ext = input("1. What file extension do you want to look for? (e.g., .png, mp3): ").strip()
    if not ext:
        print("Error: You must provide a file extension.")
        return
    if not ext.startswith('.'):
        ext = '.' + ext

    # 2. Get folder location
    folder_input = input("2. What folder location? (Press Enter for current directory): ").strip()
    folder_path = Path(folder_input) if folder_input else Path.cwd()
    
    if not folder_path.is_dir():
        print(f"Error: The directory '{folder_path}' does not exist.")
        return

    # 3. Process all or just one?
    while True:
        mode = input("3. Do you want to rename [A]ll matching files or [O]ne specific file? (A/O): ").strip().lower()
        if mode in ['a', 'o']:
            break
        print("Please enter 'A' for All or 'O' for One.")

    # 4. Dry Run Mode
    dry_run_input = input("4. Enable 'Dry Run' mode? (Changes will only be printed, not applied) [y/N]: ").strip().lower()
    is_dry_run = dry_run_input == 'y'
    
    # 5. Logging Option
    log_input = input("5. Create a text log of these changes? [Y/n]: ").strip().lower()
    create_log = log_input != 'n' # Defaults to True unless they specifically type 'n'

    if is_dry_run:
        print("\n*** DRY RUN MODE ACTIVE - NO FILES WILL BE CHANGED ***")

    # Setup the log file if requested
    log_file_obj = None
    log_path = None
    if create_log:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"rename_log_{timestamp}.txt"
        log_path = folder_path / log_filename
        
        try:
            log_file_obj = open(log_path, 'w', encoding='utf-8')
            log_file_obj.write(f"--- MD5 Rename Log ({timestamp}) ---\n")
            log_file_obj.write(f"Target Folder: {folder_path.resolve()}\n")
            log_file_obj.write(f"Dry Run Mode: {'Active' if is_dry_run else 'Inactive'}\n")
            log_file_obj.write("-" * 40 + "\n")
        except Exception as e:
            print(f"Warning: Could not create log file: {e}")
            create_log = False

    # Execute based on the user's choice
    if mode == 'o':
        filename = input("   What is the specific filename? (e.g., image.png): ").strip()
        specific_file_path = folder_path / filename
        
        if specific_file_path.exists():
            rename_file_to_md5(specific_file_path, is_dry_run, log_file_obj)
        else:
            print(f"Error: The file '{filename}' was not found in '{folder_path}'.")

    elif mode == 'a':
        search_pattern = f"*{ext}"
        matching_files = list(folder_path.glob(search_pattern))
        
        if not matching_files:
            print(f"No files found ending with '{ext}' in '{folder_path}'.")
        else:
            print(f"\nFound {len(matching_files)} file(s). Processing...")
            for file_path in matching_files:
                rename_file_to_md5(file_path, is_dry_run, log_file_obj)
            
    # Clean up the log file
    if log_file_obj:
        log_file_obj.close()
        print(f"\nLog file saved to: {log_path}")

    print("Done!")

if __name__ == "__main__":
    main()