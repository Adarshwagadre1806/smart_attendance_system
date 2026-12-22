
import os
import cv2
import pickle
import face_recognition


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(
    BASE_DIR, "dataset", "student_images"
)

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "face_model.pkl"
)


def train_model():

    known_faces = []
    known_names = []

    print("\nTraining the model...\n")

  
    if not os.path.exists(DATASET_PATH):
        print("Dataset folder does not exist!")
        return

    
    for student_folder in os.listdir(DATASET_PATH):

        student_path = os.path.join(
            DATASET_PATH, student_folder
        )

        if not os.path.isdir(student_path):
            continue

        student_name = (student_folder)

        print(f"Processing images for student: {student_name}")

       
        for image_file in os.listdir(student_path):

            image_path = os.path.join(
                student_path, image_file
            )

            try:

               
                image = cv2.imread(image_path)

                if image is None:
                    print(f"Cannot read image: {image_file}")
                    continue

               
                rgb_image = cv2.cvtColor(
                    image, cv2.COLOR_BGR2RGB
                )

               
                face_encodings = face_recognition.face_encodings(
                    rgb_image
                )

                if len(face_encodings) > 0:

                    known_faces.append(face_encodings[0])

                    known_names.append(student_name)

                    print(f"Face trained: {image_file}")

                else:
                    print(f"No face found: {image_file}")

            except Exception as e:

                print(f"Error processing image: {image_file}")
                print(f"Error: {e}")

   
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
  
   
    model_data = {
        "encodings": known_faces,
        "names": known_names
    }

    with open(MODEL_PATH, "wb") as file:

        pickle.dump(model_data, file)

    print("\nTraining complete!")

    print(f"Total Faces Trained: {len(known_names)}")

    print(f"Model saved at: {MODEL_PATH}")


if __name__=="__main__":
    train_model()
