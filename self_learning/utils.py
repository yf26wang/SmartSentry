import firebase_admin
from firebase_admin import credentials, storage
import os
import datetime

# Initialize Firebase with a service account
def initialize_firebase(service_account_file, bucket_name):
    """
    Initialize the Firebase Admin SDK.

    Args:
        service_account_file (str): Path to the service account JSON file.
        bucket_name (str): Firebase Storage bucket name.

    Returns:
        Bucket: Reference to the Firebase Storage bucket.
    """
    if not firebase_admin._apps:  # Ensure Firebase isn't initialized multiple times
        cred = credentials.Certificate(service_account_file)
        firebase_admin.initialize_app(cred, {"storageBucket": bucket_name})
    return storage.bucket()

def get_confirmed_folder_names_from_firebase(bucket, base_path="faces"):
    """
    Fetch a list of all confirmed face folder names from Firebase Storage.

    Args:
        bucket (Bucket): Reference to the Firebase Storage bucket.
        base_path (str): The base path to search for confirmed folders.

    Returns:
        List[str]: A list of confirmed folder names.
    """
    try:
        # List all blobs in the base path
        blobs = bucket.list_blobs(prefix=base_path)
        confirmed_folders = set()

        for blob in blobs:
            # Extract folder path (everything before the first '/')
            folder_path = os.path.dirname(blob.name)
            if folder_path.startswith("faces_confirmed_familiar"):
                confirmed_folders.add(folder_path)

        return list(confirmed_folders)

    except Exception as e:
        print(f"Error fetching confirmed folders: {e}")
        return []

def update_training_data(folder_name, bucket, folder_manager, training_names, limit=500):
    """
    Updates the training data using the given folder name.

    Args:
        folder_name (str): The folder name containing new images.
        bucket (google.cloud.storage.bucket.Bucket): The Firebase storage bucket.
        folder_manager (FolderManager): Instance of FolderManager to handle folder name construction.
        training_names (set): A pre-fetched set of existing training folder names.
        limit (int): Maximum number of files allowed in a training folder.
    """
    try:
        # Extract the person's name from the folder
        name_part = folder_name.split("_")[3]
        training_folder_name = folder_manager.get_training_folder(name_part)

        # Check if the training folder exists
        training_folder_exists = training_folder_name in training_names

        # Get all files in the confirmed folder
        confirmed_files = list(bucket.list_blobs(prefix=folder_name))
        if not confirmed_files:
            print(f"No files found in {folder_name}. Skipping...")
            return

        # Copy files to the training folder
        for file in confirmed_files:
            file_name = os.path.basename(file.name)
            if file_name:
                current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
                destination_name = f"{training_folder_name}/{file_name}_{current_time}"
                print(f"Processing file: {file_name} -> {destination_name}")
                bucket.copy_blob(file, bucket, destination_name)

        # Update the training folder list if a new folder was created
        if not training_folder_exists:
            training_names.add(training_folder_name)
            print(f"Created new training folder: {training_folder_name}")

        # Enforce training data limit
        enforce_training_data_limit(bucket, training_folder_name)

        print(f"Updated training folder: {training_folder_name}")

    except Exception as e:
        print(f"Error updating training data for {folder_name}: {e}")

def enforce_training_data_limit(bucket, training_folder_name, limit=10):
    blobs = list(bucket.list_blobs(prefix=training_folder_name))
    blobs_sorted = sorted(blobs, key=lambda x: x.time_created)  # Sort by creation time

    # Remove oldest files if limit exceeded
    if len(blobs_sorted) > limit:
        for blob in blobs_sorted[: len(blobs_sorted) - limit]:
            print(f"Deleting: {blob.name}")
            blob.delete()

# Fetch existing training folder names once
def get_existing_training_folders(bucket, base_path="training_data"):
    blobs = bucket.list_blobs(prefix=base_path)
    training_folders = set()

    for blob in blobs:
        folder_path = os.path.dirname(blob.name)
        if folder_path.startswith(base_path):
            training_folders.add(folder_path)

    return training_folders

def delete_weekly_face_folders(bucket, base_path="faces"):
    """
    Deletes all folders in the root directory starting with the specified base path.

    Args:
        bucket (google.cloud.storage.bucket.Bucket): The Firebase bucket.
        base_path (str): The base path for folders to delete (default is "faces").
    """
    try:
        # List all blobs starting with the base path
        blobs = list(bucket.list_blobs(prefix=base_path))
        folder_paths = set(os.path.dirname(blob.name) for blob in blobs if blob.name.startswith(base_path))

        for folder_path in folder_paths:
            print(f"Deleting folder: {folder_path}")

            # Delete all blobs within the folder
            folder_blobs = bucket.list_blobs(prefix=f"{folder_path}/")
            for blob in folder_blobs:
                print(f"Deleting file: {blob.name}")
                blob.delete()

            print(f"Deleted all files in folder: {folder_path}")

        print("All face folders deleted successfully.")

    except Exception as e:
        print(f"Error deleting face folders: {e}")



if __name__ == "__main__":
    # Path to your Firebase service account JSON file
    service_account_file = "./wifi-kill-9003f-firebase-adminsdk-zyylo-7a130a97db.json"
    bucket_name = "wifi-kill-9003f.appspot.com"

    # Initialize Firebase
    bucket = initialize_firebase(service_account_file, bucket_name)

    # Get confirmed folders
    confirmed_folders = get_confirmed_folder_names_from_firebase(bucket)
    print("Confirmed Folders:", confirmed_folders)

