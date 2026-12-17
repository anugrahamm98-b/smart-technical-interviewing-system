import mysql.connector


def get_db_connection():

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="smart_interview"
    )

    return connection


def create_questions_table():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            category VARCHAR(100) NOT NULL,
            difficulty VARCHAR(50) NOT NULL,
            question TEXT NOT NULL,
            expected_answer TEXT NOT NULL,
            keywords TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    cursor.close()
    connection.close()


if __name__ == "__main__":

    connection = get_db_connection()

    if connection.is_connected():
        print("MySQL connection successful!")

    connection.close()

    create_questions_table()

    print("Questions table is ready!")