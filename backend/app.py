from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2

app = Flask(__name__)
CORS(app)

DB_PARAMS = {
    "host": "database",
    "database": "projekt_db",
    "user": "admin",
    "password": "secretpassword"
}

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    conn = psycopg2.connect(**DB_PARAMS)
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    (data['username'], data['password'], 'user')) # По умолчанию роль user
        conn.commit()
        return jsonify({"success": True})
    except:
        return jsonify({"success": False, "message": "User exists"}), 400
    finally:
        cur.close()
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    conn = psycopg2.connect(**DB_PARAMS)
    cur = conn.cursor()
    cur.execute("SELECT role FROM users WHERE username = %s AND password = %s",
                (data['username'], data['password']))
    user = cur.fetchone()
    cur.close()
    conn.close()
    
    if user:
        return jsonify({"success": True, "role": user[0]})
    return jsonify({"success": False}), 401

@app.route('/users', methods=['GET'])
def get_users():
    conn = psycopg2.connect(**DB_PARAMS)
    cur = conn.cursor()
    cur.execute("SELECT username, role FROM users")
    users = [{"username": u[0], "role": u[1]} for u in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(users)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)