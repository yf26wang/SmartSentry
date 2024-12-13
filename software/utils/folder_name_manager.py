import datetime

class FolderManager:
    def __init__(self, base_path="/data"):
        """
        Initialize the FolderManager with a base directory path.

        Args:
            base_path (str): The base directory where all folders are stored.
        """
        
        self.base_path = base_path

    def get_training_folder(self, name):
        """
        Generate the folder name for training data.

        Args:
            name (str): The name associated with the training data.

        Returns:
            str: Full path to the training folder.
        """
        if not name:
            raise ValueError("Training folder name must be provided.")
        return f"{self.base_path}/training_data_{name}"

    def get_frames_folder(self, timestamp):
        """
        Generate the folder name for frames.

        Args:
            timestamp (str): The timestamp for the frames folder.

        Returns:
            str: Full path to the frames folder.
        """
        if not timestamp:
            raise ValueError("Timestamp for frames must be provided.")
        return f"{self.base_path}/frames_{timestamp}"

    def get_faces_folder(self, label, familiarity, name, timestamp):
        """
        Generate the folder name for faces.

        Args:
            label (str): Label for the folder (e.g., "confirmed" or "unconfirmed").
            familiarity(str): Familiarity of the person (e.g., "familiar" or "unfamiliar").
            name (str): The name associated with the folder (e.g., "JohnDoe").
            timestamp (str): The timestamp for the folder.

        Returns:
            str: Full path to the faces folder.
        """
        if not label or not familiarity or not name or not timestamp:
            raise ValueError("Label, familiarity, name, and timestamp must be provided for faces folder.")


        if label not in ["confirmed", "unconfirmed"]:
            raise ValueError("label must be 'confirmed' or 'unconfirmed'.")

        if familiarity not in ["familiar", "unfamiliar"]:
            raise ValueError("Familiarity must be 'familiar' or 'unfamiliar'.")


        parts = ["faces", label, familiarity, name, timestamp]
        folder_name = "_".join(parts)
        return f"{self.base_path}/{folder_name}"

    def get_videos_folder(self):
        """
        Generate the folder name for videos.

        Returns:
            str: Full path to the videos folder.
        """
        return f"{self.base_path}/videos"

    def get_faces_video_folder_name(self, faces_folder_name):
        """
        Generate the video folder name matching its corresponding faces folder.

        Args:
            faces_folder_name (str): The faces folder name.

        Returns:
            str: Full path to the video folder matching the faces folder name.
        """
        if not faces_folder_name:
            raise ValueError("Faces folder name must be provided.")
        return f"{self.base_path}/videos/{faces_folder_name}"

# Example usage
if __name__ == "__main__":
    # Initialize the FolderManager
    folder_manager = FolderManager(base_path="/project/data")

    try:
        # Test Training Data Folder
        print("Training Folder:", folder_manager.get_training_folder("JohnDoe"))

        # Test Frames Folder
        current_timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        print("Frames Folder:", folder_manager.get_frames_folder(current_timestamp))

        # Test Faces Folder
        print("Faces Folder:", folder_manager.get_faces_folder(label="confirmed", familiarity="familiar", name="JohnDoe", timestamp=current_timestamp))

        # Test Videos Folder
        print("Videos Folder:", folder_manager.get_videos_folder())

        # Test Video Matching Faces Folder
        faces_folder = folder_manager.get_faces_folder(label="confirmed", familiarity="familiar", name="JohnDoe", timestamp=current_timestamp)
        print("Video Matching Faces Folder:", folder_manager.get_faces_video_folder_name(faces_folder))

    except ValueError as e:
        print(f"Error: {e}")
