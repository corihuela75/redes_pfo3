import socket
import struct
import json
import uuid  # 👈 para generar IDs únicos

HOST = '127.0.0.1'
PORT = 65432  # asegúrate de que coincida con tu servidor

def send_task(task):
    payload = json.dumps(task).encode('utf-8')
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(struct.pack('>I', len(payload)) + payload)

        # recibir respuesta
        raw_len = s.recv(4)
        if not raw_len:
            raise RuntimeError('no response')
        msg_len = struct.unpack('>I', raw_len)[0]
        data = b''
        while len(data) < msg_len:
            chunk = s.recv(msg_len - len(data))
            if not chunk:
                break
            data += chunk
        return json.loads(data.decode('utf-8'))

if __name__ == '__main__':
    # 🔹 Generar un ID único por tarea
    task = {
        'task_id': str(uuid.uuid4()),  
        'action': 'sum',
        'args': [1, 2, 3, 4]
    }

    print('Enviando tarea:', task)
    resp = send_task(task)
    print('Respuesta:', resp)
