
import os
import csv

DATASET_PATH = "dataset/student_images"
CSV_FILE = "database/student.csv"


def register_student():
    print("...Registering a new student...")

    student_id = input("Enter Student ID: ").strip()
    student_name = input("Enter Student Name: ").strip()

   
    if not student_id or not student_name:
        print("Student ID and Name cannot be empty.")
        return

    
    os.makedirs(DATASET_PATH, exist_ok=True)
    os.makedirs(os.path.dirname(CSV_FILE), exist_ok=True)


    folder_name = f"{student_id}_{student_name}"
    student_folder = os.path.join(DATASET_PATH, folder_name)

    os.makedirs(student_folder, exist_ok=True)

    
    file_exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)

       
        if not file_exists or os.path.getsize(CSV_FILE) == 0:
            writer.writerow(["student_id", "student_name"])

       
        writer.writerow([student_id, student_name])

    print("Student registered successfully!")
    print(f"Folder created at: {student_folder}")


if __name__ == "__main__":
    register_student()
