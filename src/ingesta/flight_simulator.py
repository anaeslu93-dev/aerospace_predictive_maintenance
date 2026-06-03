import os
import time
import json
import random
from datetime import datetime
import boto3

# 1. Configuración de la conexión al AWS S3 Local (MinIO)
s3_client = boto3.client(
    's3',
    endpoint_url='http://localhost:9000',  # El puerto de la API de datos de Docker
    aws_access_key_id='aerospace_admin',
    aws_secret_access_key='password_proyecto_aerospace',
    region_name='us-east-1'
)

BUCKET_NAME = 'telemetry-raw-bucket'

def init_s3_bucket():
    """Asegura que el contenedor de almacenamiento tenga la carpeta (bucket) lista"""
    try:
        s3_client.create_bucket(Bucket=BUCKET_NAME)
        print(f" Almacenamiento S3 listo. Bucket '{BUCKET_NAME}' verificado.")
    except s3_client.exceptions.BucketAlreadyExists:
        pass
    except s3_client.exceptions.BucketAlreadyOwnedByYou:
        pass

def generate_flight_record(flight_id, cycle):
    """
    Simula la física de los sensores del ala basándose en las curvas de fatiga de la NASA.
    Introduce anomalías y nulos aleatorios para simular fallos de sensor reales.
    """
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    # Simulación de telemetría de vuelo básica
    altitude = round(random.uniform(15000, 32000), 2)
    airspeed = round(random.uniform(280, 440), 2)
    
    # Comportamiento base de los sensores de fibra óptica (Micro-strain)
    # A más ciclos de vuelo acumulados, mayor es la deformación base (desgaste)
    wear_factor = cycle * 0.05
    strain_1 = round(random.uniform(120, 180) + wear_factor, 4)
    strain_2 = round(random.uniform(115, 175) + wear_factor, 4)
    strain_3 = round(random.uniform(130, 195) + (wear_factor * 1.2), 4) # Sensor crítico
    strain_4 = round(random.uniform(110, 165) + wear_factor, 4)
    
    # Vibración estructural (G-Force)
    vibration = round(random.uniform(1.1, 2.8) + (cycle * 0.002), 3)
    thermal_gradient = round(random.uniform(-45.0, -15.0), 2) # Temperaturas a gran altitud
    
    # Crear el JSON con el registro del milisegundo actual
    record = {
        "timestamp": timestamp,
        "flight_id": flight_id,
        "altitude": altitude,
        "airspeed": airspeed,
        "strain_sensor_1": strain_1,
        "strain_sensor_2": strain_2,
        "strain_sensor_3": strain_3,
        "strain_sensor_4": strain_4,
        "vibration_g": vibration,
        "thermal_gradient": thermal_gradient,
        "cycles_count": cycle
    }
    
    # Introducir suciedad en el flujo
    # 5% de probabilidad de que un sensor falle y devuelva Nulo (None) o un string corrupto
    if random.random() < 0.05:
        record["strain_sensor_3"] = None
    if random.random() < 0.03:
        record["vibration_g"] = "ERR_TIMEOUT"
        
    return record

def start_simulation(total_flights=3):
    """Orquesta la generación de datos y su subida automática a MinIO"""
    init_s3_bucket()
    
    print(" Arrancando generador de telemetría aerospacial")
    
    for f in range(1, total_flights + 1):
        flight_id = f"FLIGHT_TEST_{2026}_{f:03d}"
        # Simulamos que cada avión tiene un histórico de ciclos de fatiga acumulados
        accumulated_cycles = random.randint(10, 150)
        
        print(f" Avión en el aire: {flight_id} (Ciclos acumulados de la estructura: {accumulated_cycles})")
        
        flight_data = []
        # Cada vuelo genera una ráfaga de 30 registros de telemetría instantánea
        for _ in range(30):
            record = generate_flight_record(flight_id, accumulated_cycles)
            flight_data.append(record)
            time.sleep(0.1) # Simula el paso del tiempo real en los sensores
            
        # Nombre del archivo JSON que subiremos a la nube local
        file_name = f"telemetry_{flight_id}_{int(time.time())}.json"
        
        # Guardar temporalmente en memoria y subir a MinIO
        json_data = json.dumps(flight_data, indent=4)
        
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=f"raw_flights/{file_name}",
            Body=json_data,
            ContentType='application/json'
        )
        print(f"Archivo subido con éxito a la nube: raw_flights/{file_name}")
        
    print("Simulación completada. Los datos crudos esperan en el servidor S3.")

if __name__ == "__main__":
    # Arranca el simulador para generar 5 vuelos de prueba completos
    start_simulation(total_flights=5)