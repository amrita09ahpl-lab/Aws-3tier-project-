import os
import pymysql
from dotenv import load_dotenv
from flask import Flask, request, jsonify

load_dotenv(os.path.join(os.path.dirname(__file__), "config.env"))

app = Flask(__name__)


def get_db():
    return pymysql.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASS"],
        database=os.environ.get("DB_NAME", "taskdb"),
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
    )


@app.route("/health")
def health():
    # Used by the ALB target group health check
    return {"status": "ok"}


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, done, created_at FROM tasks ORDER BY id DESC")
            rows = cur.fetchall()
        for r in rows:
            r["created_at"] = r["created_at"].isoformat()
            r["done"] = bool(r["done"])
        return jsonify(rows)
    finally:
        conn.close()


@app.route("/api/tasks", methods=["POST"])
def add_task():
    title = (request.get_json(silent=True) or {}).get("title", "").strip()
    if not title:
        return {"error": "title required"}, 400
    if len(title) > 255:
        return {"error": "title too long"}, 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
        conn.commit()
        return {"message": "created"}, 201
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def toggle_task(task_id):
    done = bool((request.get_json(silent=True) or {}).get("done", False))
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE tasks SET done = %s WHERE id = %s", (int(done), task_id))
        conn.commit()
        return {"message": "updated"}
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
        return {"message": "deleted"}
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
