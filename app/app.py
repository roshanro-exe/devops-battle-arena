from flask import Flask, jsonify, request
import mysql.connector
import os

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "gameuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "gamepass")
DB_NAME = os.getenv("DB_NAME", "gamedb")


def get_db_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


@app.route("/")
def home():
    return jsonify({
        "application": "DevOps Battle Arena",
        "status": "running"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "UP",
        "server": "DevOps Battle Arena"
    })


@app.route("/players", methods=["POST"])
def create_player():

    data = request.get_json()

    username = data.get("username")

    if not username:
        return jsonify({
            "error": "username is required"
        }), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO players (username, score) VALUES (%s, %s)",
        (username, 0)
    )

    connection.commit()

    player_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return jsonify({
        "message": "Player created",
        "player_id": player_id,
        "username": username
    }), 201


@app.route("/players", methods=["GET"])
def get_players():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT id, username, score FROM players ORDER BY score DESC"
    )

    players = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(players)


@app.route("/players/<int:player_id>/score", methods=["POST"])
def update_score(player_id):

    data = request.get_json()

    score = data.get("score")

    if score is None:
        return jsonify({
            "error": "score is required"
        }), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE players SET score = %s WHERE id = %s",
        (score, player_id)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({
        "message": "Score updated",
        "player_id": player_id,
        "score": score
    })


@app.route("/leaderboard")
def leaderboard():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT username, score FROM players ORDER BY score DESC LIMIT 10"
    )

    leaderboard = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(leaderboard)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )
