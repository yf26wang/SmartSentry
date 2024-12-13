'''
if received a signal:
    create a folder
    start spy on the folder and constrcuting videos based on frames coming to the folder
    while receiving images: (maybe make this in a thread or something, run in parallel)
        put the frames in the folder
    For frames already used to construct videos:
        extract faces from the frames ans store in a new folder  and keep the original frames
        run face image quality score for the face images
        if score > some threadhold
            store face in a priority queue, with higher score be the top of queue
        if priority queue reach a limit
            stop all the face image quality score and the queue thing, while still perform the extract face(maybe the extract face can also be a parallel task?)
            run the top five images from the p queue again our model and get a result on who it is and make the folder be that name

if stop receiving images, wait for the video to be complete constructed and store some where
and by this time, maybe wait a while, all the frames should be face images and be stored under that folder.
the folder and the video should be labeled with the result of our model result
'''


# import os
# import threading
# import queue
# from collections import deque
# import cv2  # For video construction and face extraction

# # Constants
# FACE_QUALITY_THRESHOLD = 0.8
# PRIORITY_QUEUE_LIMIT = 60
# RESULT_FOLDER = "results"

# # Priority Queue for storing high-quality faces
# face_priority_queue = queue.PriorityQueue()
# stop_signal = threading.Event()

# # Helper function to calculate face quality (placeholder)
# def calculate_face_quality(face_image):
#     return 0

# def run_inference_on_faces(faces):
#     return "stranger"

# # Thread to watch folder and construct video
# def video_constructor(folder_path, video_path):
#     print(f"Constructing video from frames in {folder_path}...")
#     frames = deque()
#     while not stop_signal.is_set():
#         for file_name in sorted(os.listdir(folder_path)):
#             if file_name.endswith(".jpg") and file_name not in frames:
#                 frames.append(file_name)
#         if len(frames) > 0:
#             frame = cv2.imread(os.path.join(folder_path, frames.popleft()))
#             # Append to video writer (placeholder)
#     print(f"Video construction complete. Video stored at {video_path}")

# # Thread to extract faces and manage quality scoring
# def face_processor(folder_path):
#     print(f"Processing frames in {folder_path}...")
#     for file_name in sorted(os.listdir(folder_path)):
#         if file_name.endswith(".jpg"):
#             frame_path = os.path.join(folder_path, file_name)
#             frame = cv2.imread(frame_path)
#             # Extract faces (placeholder logic)
#             faces = []  # Replace with actual face detection logic
#             for face in faces:
#                 quality = calculate_face_quality(face)
#                 if quality > FACE_QUALITY_THRESHOLD:
#                     face_priority_queue.put((-quality, face))
#                     if face_priority_queue.qsize() >= PRIORITY_QUEUE_LIMIT:
#                         print("Priority queue limit reached. Stopping quality scoring...")
#                         return

# # Main function
# def inference_flow(signal_received):
#     if signal_received:
#         folder_path = "temp_frames"
#         video_path = "constructed_video.mp4"
#         os.makedirs(folder_path, exist_ok=True)
#         os.makedirs(RESULT_FOLDER, exist_ok=True)

#         # Start threads
#         threading.Thread(target=video_constructor, args=(folder_path, video_path)).start()
#         threading.Thread(target=face_processor, args=(folder_path,)).start()

#         print("Inference flow started.")

#         # Wait for signal to stop
#         stop_signal.wait()

#         # Perform cleanup and labeling
#         while not face_priority_queue.empty():
#             top_faces = [face_priority_queue.get() for _ in range(min(5, face_priority_queue.qsize()))]
#             results = run_inference_on_faces([face for _, face in top_faces])

#         # Save final results (placeholder)
#         print(f"Final results: {results}. Labeling folder and video.")
#         os.rename(folder_path, os.path.join(RESULT_FOLDER, results[0]))
#         os.rename(video_path, os.path.join(RESULT_FOLDER, results[0] + ".mp4"))

#     else:
#         print("No signal received. Waiting...")

# # Signal received simulation
# try:
#     inference_flow(signal_received=True)
# except KeyboardInterrupt:
#     stop_signal.set()
