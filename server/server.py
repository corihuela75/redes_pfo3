import socket
import sqlite3
import json
import struct
import threading
from concurrent.futures import ThreadPoolExecutor

# Configuración del servidor
HOST = "127.0.0.1"
PORT = 65432
DB_FILE = "mi_proyecto.db"

# Pool de hilos para procesar tareas concurrentemente
executor = ThreadPoolExecutor(max_workers=5)

# ------------------ BASE DE DATOS ------------------

def db_connect():
    """Establece conexión a la base SQLite."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Crea las tablas si no existen."""
    conn = db_connect()
    cursor = conn.cursor()

    # Tabla de usuarios (ejemplo)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    # Tabla de tareas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            task_id TEXT PRIMARY KEY,
            action TEXT,
            args TEXT,
            status TEXT,
            result TEXT
        )
    """)

    conn.commit()
    conn.close()

def insert_task(task):
    """Guarda una nueva tarea en la base de datos."""
    conn = db_connect()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tareas (task_id, action, args, status) VALUES (?, ?, ?, ?)",
        (task['task_id'], task['action'], json.dumps(task.get('args')), 'pending')
    )
    conn.commit()
    cur.close()
    conn.close()

def update_task(task_id, result):
    """Actualiza el resultado de una tarea."""
    conn = db_connect()
    cur = conn.cursor()
    cur.execute(
        "UPDATE tareas SET status=?, result=? WHERE task_id=?",
        ('done', json.dumps(result), task_id)
    )
    conn.commit()
    cur.close()
    conn.close()

# ------------------ SOCKETS ------------------

def recv_msg(conn):
    """Recibe un mensaje con longitud prefijada."""
    raw_len = conn.recv(4)
    if not raw_len:
        return None
    msg_len = struct.unpack('>I', raw_len)[0]
    data = b''
    while len(data) < msg_len:
        chunk = conn.recv(msg_len - len(data))
        if not chunk:
            break
        data += chunk
    return data

def send_msg(conn, obj):
    """Envía un objeto JSON con longitud prefijada."""
    payload = json.dumps(obj).encode('utf-8')
    conn.sendall(struct.pack('>I', len(payload)) + payload)

def process_task(task):
    """Procesa una tarea (sumar, multiplicar, etc.)."""
    insert_task(task)
    action, args = task.get('action'), task.get('args', [])
    if action == 'sum':
        result = sum(args)
    elif action == 'mul':
        res = 1
        for a in args:
            res *= a
        result = res
    else:
        result = {'error': 'unknown action'}
    update_task(task['task_id'], result)
    return {'task_id': task['task_id'], 'status': 'ok', 'result': result}

def handle_connection(conn, addr):
    """Atiende una conexión de cliente."""
    try:
        raw = recv_msg(conn)
        if not raw:
            return
        task = json.loads(raw.decode('utf-8'))
        future = executor.submit(process_task, task)
        result = future.result()
        send_msg(conn, result)
    except Exception as e:
        send_msg(conn, {'status': 'error', 'message': str(e)})
    finally:
        conn.close()

def serve():
    """Inicia el servidor principal."""
    init_db()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        print(f"Servidor escuchando en {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            threading.Thread(target=handle_connection, args=(conn, addr), daemon=True).start()

if __name__ == '__main__':
    serve()
