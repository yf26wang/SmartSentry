import os
import glob
import numpy as np
import joblib
import face_recognition
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GridSearchCV
from tqdm import tqdm
from definitions import ROOT_DIR

def load_images_and_labels(folder):
    images = []
    labels = []
    class_names = os.listdir(folder)
    for class_name in class_names:
        class_folder = os.path.join(folder, class_name)
        if os.path.isdir(class_folder):
            image_files = glob.glob(os.path.join(class_folder, '*.jpg')) + glob.glob(os.path.join(class_folder, '*.png'))
            for image_file in tqdm(image_files, desc=f'Loading {class_name} images'):
                image = face_recognition.load_image_file(image_file)
                face_bounding_boxes = face_recognition.face_locations(image)
                if len(face_bounding_boxes) == 1:
                    face_encodings = face_recognition.face_encodings(image, known_face_locations=face_bounding_boxes)
                    if face_encodings:
                        images.append(face_encodings[0])
                        labels.append(class_name)
    return images, labels

def train_random_forest_model(train_folder):
    print(f"Loading training images from {train_folder}...")
    X_train, y_train = load_images_and_labels(train_folder)

    if not X_train:
        print("No images found or no faces detected in the training data.")
        return

    print("Creating face embeddings...")
    X_train = np.array(X_train)
    y_train = np.array(y_train)

    print("Training Random Forest model...")

    # Define the pipeline
    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('rf', RandomForestClassifier())
    ])

    # Define the parameter grid for hyperparameter tuning
    param_grid = {
        'rf__n_estimators': [50, 100, 200],
        'rf__max_depth': [None, 10, 20, 30],
        'rf__min_samples_split': [2, 5, 10],
        'rf__min_samples_leaf': [1, 2, 4]
    }

    # Perform GridSearchCV to find the best hyperparameters
    grid_search = GridSearchCV(pipeline, param_grid, cv=5, verbose=2, n_jobs=-1)
    grid_search.fit(X_train, y_train)

    # Get the best model from the grid search
    best_model = grid_search.best_estimator_

    # Save the best model to a file
    model_filename = 'face_recognition_rf_model.pkl'
    if os.path.exists(model_filename):
        os.remove(model_filename)
    joblib.dump(best_model, model_filename)
    print(f"Random Forest model saved as {model_filename}")

    # Print the best parameters
    print(f"Best parameters found: {grid_search.best_params_}")

if __name__ == "__main__":
    train_folder = os.path.join(ROOT_DIR, "datasets/processed/train")
    train_random_forest_model(train_folder)