
import cv2
import os
import csv
import pickle
import face_recognition
import numpy as np
from datetime import datetime
import sqlite3


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR,"models","face_model.pkl")

ATTENDANCE_FILE = os.path.join(BASE_DIR,"attendance","attendance.csv")



def mark_attendance( student_id,
    student_name 
): 

    today_date = datetime.now().strftime( 
        "%d-%m-%Y" 
    ) 

    current_time = datetime.now().strftime( 
        "%H:%M:%S" 
    ) 

    already_marked = False  

    connection = sqlite3.connect( 
        os.path.join( 
            BASE_DIR, 
            "database", 
            "attendance.db" 
        ) 
    ) 

    cursor = connection.cursor() 

    cursor.execute(""" 
        SELECT * 
        FROM attendance 
        WHERE student_id = ? 
        AND date = ? 
    """, ( 
        student_id, 
        today_date 
    )) 

    existing_record = ( 
        cursor.fetchone() 
    ) 

    if existing_record: 
        already_marked = True 

    if not already_marked: 

        cursor.execute(""" 
            INSERT INTO attendance 
            ( 
                student_id, 
                date, 
                time 
            ) 
            VALUES (?, ?, ?) 
        """, ( 
            student_id, 
            today_date, 
            current_time 
        )) 

        connection.commit() 

    connection.close() 


    file_exists = os.path.exists( 
        ATTENDANCE_FILE 
    ) 

    if not already_marked: 

        with open( 
            ATTENDANCE_FILE, 
            "a", 
            newline="" 
        ) as file: 

            writer = csv.writer( 
                file 
            ) 

            if ( 
                not file_exists 
                or 
                os.path.getsize( 
                    ATTENDANCE_FILE 
                ) == 0 
            ): 
                writer.writerow([ 
                    "student_name", 
                    "date", 
                    "time" 
                ]) 

            writer.writerow([ 
                student_name, 
                today_date, 
                current_time 
            ]) 

        print( 
            f"Attendance Marked: " 
            f"{student_name}" 
        )
if __name__ == "__main__":
    mark_attendance("001","Adarsh")

