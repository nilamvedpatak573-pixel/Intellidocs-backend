from flask import request, jsonify
from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash


# ---------------- REGISTER ----------------

def register():

    print("===== REGISTER API CALLED =====")
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    usertype = "user"


    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required"
        }), 400



    conn = get_connection()
    cursor = conn.cursor(dictionary=True)


    # Check existing user

    cursor.execute(
        "SELECT * FROM users WHERE email=%s",
        (email,)
    )

    existing_user = cursor.fetchone()


    if existing_user:

        cursor.close()
        conn.close()

        return jsonify({
            "success":False,
            "message":"Email already registered"
        }),400



    # Hash password

    hashed_password = generate_password_hash(password)



    sql = """
    INSERT INTO users(email,password,usertype)
    VALUES(%s,%s,%s)
    """


    cursor.execute(
        sql,
        (
            email,
            hashed_password,
            usertype
        )
    )


    conn.commit()

    cursor.close()
    conn.close()



    return jsonify({
        "success":True,
        "message":"Registration successful"
    }),201




# ---------------- LOGIN ----------------


def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")


    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required"
        }),400



    conn = get_connection()

    cursor = conn.cursor(dictionary=True)


    cursor.execute(
        "SELECT * FROM users WHERE email=%s",
        (email,)
    )


    user = cursor.fetchone()
    print("Entered Email:", email)
    print("Entered Password:", password)
    print("Database User:", user)


    cursor.close()
    conn.close()



    if user:

        if check_password_hash(user["password"], password):

            return jsonify({
                "success": True,
                "message": "Login successful",
                "user": {
                    "email": user["email"],
                    "usertype": user["usertype"]
                }
            }),200



    return jsonify({
        "success": False,
        "message": "Invalid email or password"
    }),401