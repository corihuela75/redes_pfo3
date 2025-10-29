# server.py
import socket
import struct
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

HOST = '0.0.0.0'
PORT = 5000
MAX_WORKERS = 4

executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)


def recv_msg(conn):
    # lee 4 bytes de longitud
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
    payload = json.dumps(obj).encode('utf-8')
    conn.sendall(struct.pack('>I', len(payload)) + payload)


# ejemplo de función de procesamiento de tareas
def process_task(task):
    # Simular diferentes acciones
    action = task.get('action')
    args = task.get('args', [])
    # logging
    started = datetime.utcnow().isoformat()
    if action == 'sum':
        result = sum(args)
    elif action == 'mul':
        res = 1
        for a in args:
            res *= a
        result = res
    elif action == 'sleep':
        import time
        time.sleep(task.get('seconds', 1))
        result = f'slept {task.get("seconds",1)}s'
    else:
        result = {'error': 'unknown action'}
    ended = datetime.utcnow().isoformat()
    return {'task_id': task.get('task_id'), 'status': 'ok', 'result': result, 'started': started, 'ended': ended}


def handle_connection(conn, addr):
    try:
        raw = recv_msg(conn)
        if not raw:
            return
        task = json.loads(raw.decode('utf-8'))

        # Enviar respuesta asincrónica usando pool
        future = executor.submit(process_task, task)
        result = future.result()  # bloquea aquí; para no bloquear, podrías devolver un ack y luego notificar

        send_msg(conn, result)
    except Exception as e:
        try:
            send_msg(conn, {'status': 'error', 'message': str(e)})
        except Exception:
            pass
    finally:
        conn.close()


def serve():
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
