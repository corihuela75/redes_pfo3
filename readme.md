    # PFO 3 — Rediseño como Sistema Distribuido (Cliente-Servidor)

##  README del Proyecto

###  Descripción

Este proyecto implementa un **sistema distribuido cliente-servidor** en Python usando **sockets**, con posibilidad de escalar hacia una arquitectura más completa con **RabbitMQ**, **PostgreSQL** y **S3/MinIO**.

Forma parte del PFO 3: *Rediseño como Sistema Distribuido*, donde se busca aplicar conceptos de concurrencia, comunicación entre procesos y diseño distribuido.

###  Componentes

* **Cliente (client.py)**: Envía tareas al servidor y espera el resultado.
* **Servidor (server.py)**: Recibe tareas, las procesa usando un *pool* de hilos y devuelve el resultado.

###  Arquitectura

```mermaid
flowchart LR
  subgraph Users
    Mobile["Cliente Móvil"]
    Web["Cliente Web"]
  end

  subgraph LB[Balanceador de Carga]
    direction TB
    LBNode["Nginx / HAProxy"]
  end

  subgraph AppCluster[Servidores de Aplicación]
    direction LR
    App1["Worker Server 1 (pool de hilos)"]
    App2["Worker Server 2 (pool de hilos)"]
    AppN["Worker Server N (pool de hilos)"]
  end

  subgraph MQ[Cola de Mensajes]
    Rabbit["RabbitMQ"]
  end

  subgraph Storage[Almacenamiento]
    PG["PostgreSQL (cluster)"]
    S3["S3 / MinIO"]
  end

  Mobile --> LBNode
  Web --> LBNode
  LBNode --> App1
  LBNode --> App2
  LBNode --> AppN
  App1 --> Rabbit
  App2 --> Rabbit
  AppN --> Rabbit
  Rabbit --> App1
  Rabbit --> App2
  Rabbit --> AppN
  App1 --> PG
  App2 --> PG
  AppN --> PG
  App1 --> S3
  App2 --> S3
  AppN --> S3

  style LBNode fill:#ffe6cc,stroke:#cc6600
  style Rabbit fill:#e6f2ff,stroke:#1a73e8
  style PG fill:#e6ffe6,stroke:#2e7d32
  style S3 fill:#fff0f0,stroke:#c62828
```

###  Requisitos

Python 3.10 o superior.

###  Instalación

```bash
# Clonar el repositorio
git clone https://github.com/corihuela75/REDES_PFO3.git
cd pfo3-REDES_PFO3

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

###  Ejecución

#### 1 Levantar el servidor

```bash
python server/server.py
```

El servidor escuchará en `0.0.0.0:5000` y aceptará tareas desde cualquier cliente conectado.

#### 2 Ejecutar un cliente de prueba

```bash
python client/client.py
```

El cliente enviará una tarea (por ejemplo, una suma) y mostrará el resultado.

### 3 Ejemplo de salida

```bash
Enviando tarea: {'task_id': 't1', 'action': 'sum', 'args': [1, 2, 3, 4]}
Respuesta: {'task_id': 't1', 'status': 'ok', 'result': 10}
```


###  Estructura del repositorio

```
pfo3-distributed/
├─ README.md
├─ requirements.txt
├─ server/
│  └─ server.py
└─ client/
   └─ client.py
```

###  Autor

Proyecto desarrollado por **Cristian Orihuela** como parte del módulo *Programación de Fundamentos de Operaciones (PFO3)*.

---

## requirements.txt

```txt
# Librerías estándar del sistema distribuido
threadpoolctl==3.5.0
psycopg2-binary==2.9.9    # (para conexión PostgreSQL futura)
pika==1.3.2               # (RabbitMQ opcional)
boto3==1.35.6             # (S3 / MinIO opcional)
```

> ✅ Nota: El código base (`client.py`, `server.py`) no requiere dependencias externas, pero las librerías están incluidas para escalar fácilmente el sistema.
