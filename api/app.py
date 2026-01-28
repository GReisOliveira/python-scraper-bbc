from flask import Flask, request, jsonify
import psycopg2
from db import get_connection

app = Flask(__name__)

@app.route("/")
def home():
    return {"status": "API NewsBot rodando"}

@app.route("/search")
def search_articles():
    keyword = request.args.get("q")

    if not keyword:
        return {"error": "Parâmetro 'q' é obrigatório"}, 400

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, title, author, url, created_at
        FROM articles
        WHERE title ILIKE %s
           OR text ILIKE %s
        ORDER BY created_at DESC
        LIMIT 20;
    """, (f"%{keyword}%", f"%{keyword}%"))

    rows = cur.fetchall()

    cur.close()
    conn.close()

    results = []
    for r in rows:
        results.append({
            "id": r[0],
            "title": r[1],
            "author": r[2],
            "url": r[3],
            "created_at": r[4].isoformat()
        })

    return jsonify(results)

if __name__ == "__main__":
    app.run(debug=True)
