import os
from datetime import datetime

import psycopg2
from flask import Flask

app = Flask(__name__)


def get_db_connection():
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise RuntimeError("DB_PASSWORD no definida en variables de entorno")
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "visitasdb"),
        user=os.getenv("DB_USER", "visitante"),
        password=password,
    )


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    return response


@app.route("/")
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS visitas (
            id SERIAL PRIMARY KEY,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cur.execute("INSERT INTO visitas (fecha) VALUES (%s)", (datetime.now(),))
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM visitas")
    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return f"¡Bienvenido! Esta página ha sido visitada {total} veces."


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    app.run(host=host, port=port, debug=False)
