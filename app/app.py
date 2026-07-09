import os
import psycopg2
from flask import Flask
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'db'),
        database=os.getenv('DB_NAME', 'visitasdb'),
        user=os.getenv('DB_USER', 'visitante'),
        password=os.getenv('DB_PASSWORD', 'secret')
    )

@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS visitas (
            id SERIAL PRIMARY KEY,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cur.execute('INSERT INTO visitas (fecha) VALUES (%s)', (datetime.now(),))
    conn.commit()
    cur.execute('SELECT COUNT(*) FROM visitas')
    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return f'¡Bienvenido! Esta página ha sido visitada {total} veces.'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)