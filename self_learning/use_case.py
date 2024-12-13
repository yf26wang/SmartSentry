import sys
import os

# Add the parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

import schedule
import time

from software.utils.folder_name_manager import FolderManager
from utils import *

def process_self_learning():
    print("Starting self-learning process...")
    # Path to your Firebase service account JSON file
    script_dir = os.path.dirname(os.path.abspath(__file__))  # Directory of the current script
    service_account_file = os.path.join(script_dir, "wifi-kill-9003f-firebase-adminsdk-zyylo-7a130a97db.json")
    bucket_name = "wifi-kill-9003f.appspot.com"

    # Initialize Firebase
    bucket = initialize_firebase(service_account_file, bucket_name)
    folder_manager = FolderManager(base_path="data")

    # Fetch existing training folders
    training_names = get_existing_training_folders(bucket, "data/training_data")

    # Fetch all confirmed folders
    confirmed_folder_names = get_confirmed_folder_names_from_firebase(bucket)
    for folder_name in confirmed_folder_names:
        update_training_data(folder_name, bucket, folder_manager, training_names)
    delete_weekly_face_folders(bucket)

    # TODO: Add train_SVM
    
    print("Self-learning process completed.")

# Schedule the task to run every week
# schedule.every().sunday.at("00:00").do(process_self_learning)

print("Testing scheduler...")
schedule.every(1).seconds.do(process_self_learning)  # Run again in 5 seconds

def run_scheduler():
    while True:
        schedule.run_pending()
        time.sleep(1)

# Start the scheduler
run_scheduler()
