import cv2
import os
from glob import glob

def create_video_from_frames(folder, frame_rate, output_video="output_video.mp4"):
    """
    Create a video from frames stored in a folder.

    Args:
        folder (str): Path to the folder containing image frames.
        frame_rate (int): Frame rate for the video.
        output_video (str): Path to save the output video. Defaults to "output_video.mp4".

    Returns:
        None
    """
    # Check if folder exists
    if not os.path.exists(folder):
        print(f"Folder not found: {folder}")
        return

    # Get list of image files sorted by filename
    image_files = sorted(glob(os.path.join(folder, "*.jpg")))
    if not image_files:
        print("No image files found in the folder.")
        return

    print(f"Found {len(image_files)} frames in the folder.")

    # Initialize video writer
    frame = cv2.imread(image_files[0])
    if frame is None:
        print(f"Error reading the first frame: {image_files[0]}")
        return

    height, width, _ = frame.shape
    video_writer = cv2.VideoWriter(
        output_video,
        cv2.VideoWriter_fourcc(*"mp4v"),
        frame_rate,
        (width, height)
    )

    # Write frames to the video
    for file in image_files:
        frame = cv2.imread(file)
        if frame is None:
            print(f"Skipping invalid frame: {file}")
            continue
        video_writer.write(frame)
        print(f"Added frame to video: {file}")

    # Release video writer
    video_writer.release()
    print(f"Video saved as: {output_video}")

if __name__ == "__main__":
    # Example: Folder and frame rate input
    folder_name = input("Enter the folder name containing frames: ")
    frame_rate = int(input("Enter the frame rate (frames per second): "))
    create_video_from_frames(folder_name, frame_rate)
