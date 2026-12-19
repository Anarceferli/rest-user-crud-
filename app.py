from flask import Flask, jsonify, request

app = Flask(__name__)

# Store users in memory
users = []
next_id = 1


def find_user(user_id):
    return next((u for u in users if u["id"] == user_id), None)


# 1. Create a new user (POST /users)
@app.route("/users", methods=["POST"])
def create_user():
    global next_id
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    # Check if the email is already in use
    if any(u["email"].lower() == email.lower() for u in users):
        return jsonify({"error": "Email already exists"}), 400

    new_user = {
        "id": next_id,
        "name": name,
        "email": email,
        "age": data.get("age"),
        "role": data.get("role", "student"),
    }
    users.append(new_user)
    next_id += 1

    return jsonify(new_user), 201


# 2. Get all users (GET /users)
@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(users), 200


# 3. Get a single user by ID (GET /users/<id>)
@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = find_user(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user), 200


# 4. Update an existing user (PUT /users/<id>)
@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    user = find_user(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    # Check if another user already has this email
    if any(u["email"].lower() == email.lower() and u["id"] != user_id for u in users):
        return jsonify({"error": "Email already exists"}), 400

    user["name"] = name
    user["email"] = email
    if "age" in data:
        user["age"] = data["age"]
    if "role" in data:
        user["role"] = data["role"]

    return jsonify(user), 200


# 5. Delete a user (DELETE /users/<id>)
@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = find_user(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    users.remove(user)
    return jsonify({"message": "User deleted successfully"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)