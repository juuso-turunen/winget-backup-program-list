###############################
######## CONFIGURATION ########
###############################

# Set to True if some debug printing to console or message box in different steps is needed
DEBUG = False

# Amount of stored backups
STORED_BACKUPS_AMOUNT = 5



#####################################
######## THE MAGIC BEGINS... ########
#####################################

import subprocess
import datetime
import glob
import re
import os
import ctypes
import sys

def create_message_box(title, message):
    ctypes.windll.user32.MessageBoxW(0, message, title, 0)

if DEBUG:
    create_message_box("", "Running...")

# The path for backups
save_path = None
try:
    save_path = sys.argv[1]
except IndexError:
    print("ERROR: The backup path is required as an argument", file=sys.stderr)
    exit(1)

# Timestamp and formatting it
current_datetime = datetime.datetime.now()
datetime_format = "%Y%m%d%H%M%S"
f_current_datetime = current_datetime.strftime(datetime_format)

def get_backup_files():
    return glob.glob(save_path + "\\winget-export-program-list-*.json")

# Search the backup files
backup_files = get_backup_files()

# Find the timestamp of latest backup and filename of the oldest backup file
latest_backup_datetime = datetime.datetime.min
oldest_backup_datetime = datetime.datetime.max
oldest_backup_filename = ""

if DEBUG:
    print("A list of backup files before backing up")

for backup_file in backup_files:
    if DEBUG:
        print(backup_file)

    # Extract timestamp from filename with regex
    backup_timestamp = re.search(r"winget-export-program-list-(\d+)\.json", backup_file)

    if backup_timestamp:
        # Convert timestamp from string to date object
        date_obj = datetime.datetime.strptime(backup_timestamp.group(1), datetime_format)
        if date_obj >= latest_backup_datetime:
            latest_backup_datetime = date_obj
        if date_obj <= oldest_backup_datetime:
            oldest_backup_datetime = date_obj
            oldest_backup_filename = backup_file

if DEBUG:
    print(f"Time of the latest backup: {latest_backup_datetime}")
    print(f"Time of the oldest backup: {oldest_backup_datetime}")
    print(f"File path of the oldest backup: {oldest_backup_filename}")

# Compare only dates. That's why zeroing things.
if latest_backup_datetime.replace(hour=0, minute=0, second=0, microsecond=0) < current_datetime.replace(hour=0, minute=0, second=0, microsecond=0):
    if DEBUG:
        create_message_box("", "Backing up...")

    # Run winget silently to export the list of installed programs
    subprocess.run(
        ["winget", "export", "-o", f"{save_path}\\winget-export-program-list-{f_current_datetime}.json"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=True)

    # Keep previous state of backup files
    previous_state_backup_files = backup_files

    # Update the state of backup files after trying to do a backup
    backup_files = get_backup_files()

    # Check if backup was success based on amount of backup files
    if len(backup_files) <= len(previous_state_backup_files):
        create_message_box("Error", "Backing up the program list failed!")

    # Keep only specific amount of backup files
    if len(backup_files) > STORED_BACKUPS_AMOUNT:
        if os.path.exists(oldest_backup_filename):
            os.remove(oldest_backup_filename)