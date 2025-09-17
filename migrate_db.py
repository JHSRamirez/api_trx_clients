import sqlite3
import boto3
from decimal import Decimal
import time
from tqdm import tqdm  # barra de progreso

# Configuración AWS (reemplaza con tus credenciales)
AWS_ACCESS_KEY = "ACCESS_KEY"
AWS_SECRET_KEY = "SECRET_KEY"
REGION_NAME = "us-east-1"





# Configuración DynamoDB
TABLE_NAME = "ClientesConsumos"
DB_PATH = "clientes.db"   
SOURCE_TABLE = "clientes" 


def create_dynamodb_table(dynamodb):
    """
    Crea la tabla en DynamoDB con PK compuesta: doc_tipo (HASH) + categoria (RANGE).
    Si ya existe, la reutiliza.
    """
    existing_tables = dynamodb.meta.client.list_tables()["TableNames"]

    if TABLE_NAME in existing_tables:
        print(f"⚠️ La tabla {TABLE_NAME} ya existe. Usando la existente.")
        return dynamodb.Table(TABLE_NAME)

    print(f"🛠 Creando tabla {TABLE_NAME}...")
    table = dynamodb.create_table(
        TableName=TABLE_NAME,
        KeySchema=[
            {"AttributeName": "doc_tipo", "KeyType": "HASH"},   # PK
            {"AttributeName": "categoria", "KeyType": "RANGE"} # SK
        ],
        AttributeDefinitions=[
            {"AttributeName": "doc_tipo", "AttributeType": "S"},
            {"AttributeName": "categoria", "AttributeType": "S"},
        ],
        BillingMode="PAY_PER_REQUEST"  # modo on-demand (gratis hasta cierto nivel)
    )

    # Esperar a que se cree
    table.meta.client.get_waiter("table_exists").wait(TableName=TABLE_NAME)
    print(f"✅ Tabla {TABLE_NAME} creada y lista.")
    return table


def migrate_data():
    """
    Migra los datos desde SQLite hacia DynamoDB
    """
    # Conectar a AWS DynamoDB
    dynamodb = boto3.resource(
        "dynamodb",
        region_name=REGION_NAME,
        aws_access_key_id=AWS_ACCESS_KEY,
        aws_secret_access_key=AWS_SECRET_KEY
    )

    # Crear tabla si no existe
    table = create_dynamodb_table(dynamodb)

    # Conectar a SQLite
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT documento, tipo_doc, categoria, mnt_trx_mm, num_trx, pct_mnt_tot, pct_num_trx_tot 
        FROM {SOURCE_TABLE}
    """)
    rows = cursor.fetchall()

    print(f"📊 Registros a migrar: {len(rows)}")

    # Migrar con batch_writer
    with table.batch_writer(overwrite_by_pkeys=["doc_tipo", "categoria"]) as batch:
        for row in tqdm(rows, desc="Migrando registros"):
            item = {
                # Claves para Dynamo
                "doc_tipo": f"{str(row[0])}#{str(row[1])}",  # PK adicional (documento#tipo_doc)
                "categoria": str(row[2]),

                # Campos originales que se mantienen
                "documento": str(row[0]),
                "tipo_doc": str(row[1]),

                # Métricas
                "mnt_trx_mm": Decimal(str(row[3])) if row[3] is not None else None,
                "num_trx": int(row[4]) if row[4] is not None else None,
                "pct_mnt_tot": Decimal(str(row[5])) if row[5] is not None else None,
                "pct_num_trx_tot": Decimal(str(row[6])) if row[6] is not None else None
            }

            # Eliminar claves None (Dynamo no soporta NULLs)
            item = {k: v for k, v in item.items() if v is not None}

            # Guardar en DynamoDB
            batch.put_item(Item=item)

    print("🎉 Migración completada con éxito.")


if __name__ == "__main__":
    start = time.time()
    migrate_data()
    end = time.time()
    print(f"⏱ Tiempo total: {end - start:.2f} segundos")
