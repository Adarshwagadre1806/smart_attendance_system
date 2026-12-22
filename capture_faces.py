
import cv2
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "student_images")


def capture_faces():

    student_id = input("Enter Student ID: ").strip()
    student_name = input("Enter Student Name: ").strip()

    folder_name = f"{student_id}_{student_name}"

    student_folder = os.path.join(DATASET_PATH, folder_name)

   
    if not os.path.exists(student_folder):
        print(f"Student folder '{student_folder}' does not exist.")
        return

   
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Camera could not be opened.")
        return

    image_count = 0

    print("Capturing faces. Press 'q' to quit.")

    while True:

        success, frame = camera.read()

       
        if not success:
            print("Camera Error")
            break

        cv2.imshow("Capturing Faces", frame)

       
        image_path = os.path.join(
            student_folder,
            f"{folder_name}_{image_count}.jpg"
        )

        cv2.imwrite(image_path, frame)

        image_count += 1

       
        if image_count >= 50:
            break

      
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

 
    camera.release()
    cv2.destroyAllWindows()

    print(f"Successfully captured {image_count} images!")


if __name__ == "__main__":
    capture_faces()