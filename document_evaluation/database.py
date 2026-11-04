import sqlite3
import evaluate

path : str = "document_evaluation/files/course_description_database/course_descriptions.db"


def print_raw() -> None : 
    conn = sqlite3.connect(path) 
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM classes")
    classes = cursor.fetchall()

    for c in classes : 
        print(c)

def read_data() -> list[tuple] : 
    ret_list = []
    conn = sqlite3.connect(path) 
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM classes")

    classes = cursor.fetchall()
    for c in classes : 
        ret_list.append("".join(map(str,c[1::])))

    conn.close()

    return ret_list

def add_data(new_class:tuple) -> None : 

    conn = sqlite3.connect(path) 
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            credit_hours INTEGER
        )
    """)
    try : 
        cursor.execute("INSERT INTO classes (title, description, credit_hours) VALUES (?,?,?)", new_class)
    except Exception as e : 
        print(f"Error adding data to database : {e}")
        conn.close()

    conn.commit()
    conn.close()
    # TODO rebuild vectorizer to reflect updated data
    evaluate.rebuild_course_vectorizer()

def delete_data(course_title) -> None :
    conn = sqlite3.connect(path)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM classes WHERE title = ?", (course_title,))
    conn.commit()
    conn.close()
    # TODO rebuild vectorizer to reflect updated data
    evaluate.rebuild_course_vectorizer()