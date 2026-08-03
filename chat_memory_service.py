from database import get_connection


def get_chat_history(email):

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)


    cursor.execute(
        """
        SELECT question, answer
        FROM chat_history
        WHERE user_email=%s
        ORDER BY created_at DESC
        LIMIT 5
        """,
        (email,)
    )


    history = cursor.fetchall()


    cursor.close()
    conn.close()


    return history