from flask import request, jsonify
from database import get_connection
import uuid
from werkzeug.utils import secure_filename
import os

from services.document_service import extract_text_from_pdf, extract_text_from_txt
from services.chunk_service import create_chunks
from services.embedding_service import generate_embeddings
from services.vector_service import store_document


def upload_document():

    title = request.form.get("title")

    print("FORM DATA:", request.form)
    print("FILES:", request.files)

    file = request.files.get("file")

    print("File object:", file)


    if file is None:
        return jsonify({
            "success": False,
            "message": "No file uploaded."
        }), 400


    filename = secure_filename(file.filename)

    unique_filename = f"{uuid.uuid4()}_{filename}"

    print(filename)
    print(unique_filename)


    # 1 Save uploaded file

    UPLOAD_FOLDER = "uploads"

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    filepath = os.path.join(
        UPLOAD_FOLDER,
        unique_filename
    )


    print("Full Path:", os.path.abspath(filepath))


    file.save(filepath)

    print("File saved successfully!")


    # 2 Automatically detect file type

    file_extension = filename.lower().split(".")[-1]

    document_type = file_extension.upper()


    print("Detected Type:", document_type)


    # Extract text

    text_content = ""


    if file_extension == "pdf":

        text_content = extract_text_from_pdf(filepath)


    elif file_extension == "txt":

        text_content = extract_text_from_txt(filepath)


    else:

        return jsonify({
            "success": False,
            "message": "Only PDF and TXT files are supported."
        }), 400



    print(text_content)


    # 3 Create chunks

    chunks = create_chunks(text_content)



    # 4 Generate embeddings and store in ChromaDB

    vectors = generate_embeddings(chunks)

    store_document(
        unique_filename,
        chunks,
        vectors
    )


    # 5 Save document details in database

    sql = """
    INSERT INTO documents
    (title, document_type, filename, status)
    VALUES (%s, %s, %s, %s)
    """


    conn = get_connection()

    cursor = conn.cursor(dictionary=True)


    cursor.execute(
        sql,
        (
            title,
            document_type,
            unique_filename,
            "PROCESSED"
        )
    )


    conn.commit()

    cursor.close()

    conn.close()



    return jsonify({
        "success": True,
        "message": "Document uploaded successfully."
    }), 201