# PFO 3 — Rediseño como Sistema Distribuido (Cliente-Servidor)

# README del Proyecto

## Descripción

Este proyecto implementa un **sistema distribuido cliente-servidor** en Python usando **sockets**, con almacenamiento en **SQLite** y posibilidad de escalar hacia una arquitectura más completa con **RabbitMQ**, **PostgreSQL** y **S3/MinIO**.

Forma parte del **PFO 3: Rediseño como Sistema Distribuido**, donde se aplican conceptos de **concurrencia**, **comunicación entre procesos** y **diseño distribuido escalable**.

---

## Componentes

- **Cliente (`client.py`)** → Envía tareas al servidor y espera el resultado.
- **Servidor (`server.py`)** → Recibe tareas, las procesa mediante un *pool* de hilos y devuelve la respuesta. Además, almacena los registros en una base de datos **SQLite**.

---

## Arquitectura General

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
    SQLite["SQLite (local)"]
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
  App1 --> SQLite
  App1 --> PG
  App1 --> S3

  style LBNode fill:#ffe6cc,stroke:#cc6600
  style Rabbit fill:#e6f2ff,stroke:#1a73e8
  style SQLite fill:#fffbe6,stroke:#d4af37
  style PG fill:#e6ffe6,stroke:#2e7d32
  style S3 fill:#fff0f0,stroke:#c62828
```

## Requisitos

Python 3.10 o superior

(Opcional) PostgreSQL, RabbitMQ o MinIO si se desea ampliar la arquitectura

## Instalación

1. Clonar el repositorio

```   
git clone https://github.com/corihuela75/REDES_PFO3.git
cd REDES_PFO3
```

1. Crear entorno virtual

```   
python -m venv venv
```

En Linux/Mac: ```source venv/bin/activate```

En Windows: ```venv\Scripts\activate```

3. Instalar dependencias
  
```   
pip install -r requirements.txt
```

## Ejecución

1. Levantar el servidor

```   
python server/server.py
```

El servidor escuchará en 0.0.0.0:5000 y almacenará las tareas procesadas en mi_proyecto.db (SQLite).

2. Ejecutar el cliente
   
```   
python client/client.py
```

El cliente enviará una tarea (por ejemplo, una suma) y mostrará el resultado recibido del servidor.

## Ejemplo de salida

```
Enviando tarea: {'task_id': 't1', 'action': 'sum', 'args': [1, 2, 3, 4]}
Respuesta: {'task_id': 't1', 'status': 'ok', 'result': 10}
```

## Estructura del repositorio

```
REDES_PFO3/
├── README.md
├── requirements.txt
├── mi_proyecto.db              # Base de datos SQLite (se genera automáticamente)
├── ver_db.py                   # Para ver el contenido de la base de datos  
├── server/
│   └── server.py
└── client/
    └── client.py
```

## Consulta de la base de datos

```
python ver_db.py
```

## 👨‍💻 Autor

Proyecto desarrollado por Cristian Orihuela para la PFO3 de la materia Programacion Sobre Redes en el marco de la Tecnicatura Universitaria en Desarrollo de Software.

## requirements.txt

### Dependencias base
threadpoolctl==3.5.0

### Base de datos (opcional)
psycopg2-binary==2.9.9    # PostgreSQL
sqlite-utils==3.36.0      # SQLite utilidades opcionales

#### Mensajería y almacenamiento (opcional)
pika==1.3.2               # RabbitMQ
boto3==1.35.6             # S3 / MinIO
