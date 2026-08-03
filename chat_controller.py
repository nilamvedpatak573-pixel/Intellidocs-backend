from flask import request, jsonify

from database import get_connection

from services.embedding_service import create_question_embedding
from services.vector_service import search_documents
from services.chunk_service import get_context
from services.llm_service import build_prompt, ask_question_to_groq
from services.chat_memory_service import get_chat_history as fetch_chat_history


# ASK QUESTION 

def ask_question():

    data = request.get_json()

    question = data.get("question")
    email = data.get("email")
    chat_id = data.get("chat_id")

    print("Email:", email)
    print("Question:", question)


    # Get previous conversation

    history = fetch_chat_history(email)

    print("Previous Chat:")
    print(history)



    # 1. Create embedding

    embeddings = create_question_embedding(question)

    print("Embedding created successfully.")



    # 2. Search documents

    documents = search_documents(embeddings)


    print("Search Result:")
    print(documents)



    # 3. Get document context

    context = get_context(documents)


    print("Context:")
    print(context)



    # 4. Create conversation memory text

    history_text = ""


    for chat in history:

        history_text += f"""

User:
{chat['question']}

Assistant:
{chat['answer']}

"""



    # 5. Create final prompt

    prompt = f"""

You are an AI assistant.

Use the previous conversation and document context to answer.


Previous Conversation:

{history_text}


Document Context:

{context}


Current User Question:

{question}


Answer:

"""



    # 6. Get AI answer

    answer = ask_question_to_groq(prompt)


    print("Answer:", answer)



    # 7. Save current chat in database

    conn = get_connection()

    cursor = conn.cursor()


    cursor.execute(
        """
        INSERT INTO chat_history(user_email, chat_id, question, answer)
        VALUES(%s,%s,%s,%s)
        """,
        (
            email,
            chat_id,
            question,
            answer
        )
    )

    conn.commit()

    cursor.close()

    conn.close()

    return jsonify({
        "success": True,
        "message": answer
    }), 201


#  GET CHAT HISTORY 

def get_chat_history():

    email = request.args.get("email")
    chat_id = request.args.get("chat_id")

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT question, answer
        FROM chat_history
        WHERE user_email=%s
        AND chat_id=%s
        ORDER BY created_at ASC
        """,
        (
            email,
            chat_id
        )
    )

    chats = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(
        {
            "success": True,
            "history": chats
        }
    )

def get_chat_list():

    email = request.args.get("email")

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            chat_id,
            MIN(question) AS title,
            MIN(created_at) AS created_at
        FROM chat_history
        WHERE user_email = %s
        GROUP BY chat_id
        ORDER BY created_at DESC
        """,
        (email,)
    )

    chats = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(
        {
            "success": True,
            "chats": chats
        }
    )