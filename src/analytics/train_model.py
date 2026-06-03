import os
import duckdb
import pandas as pd
import numpy as np
import joblib  # Librería para guardar y exportar los modelos
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score

# Nombre del archivo local de la base de datos DuckDB
DB_FILE = "aerospace_analytics.db"

def setup_duckdb_and_ingest():
    """FASE 1: Ingesta (Capa Bronce)"""
    print("Inicializando motor analítico DuckDB")
    con = duckdb.connect(DB_FILE)
    
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute("INSTALL json; LOAD json;")
    
    config_query = """
    SET s3_endpoint='localhost:9000';
    SET s3_access_key_id='aerospace_admin';
    SET s3_secret_access_key='password_proyecto_aerospace';
    SET s3_use_ssl=false;
    SET s3_url_style='path';
    """
    con.execute(config_query)
    
    print("Absorbiendo archivos JSON desde MinIO hacia la Capa Bronce")
    con.execute("""
        CREATE OR REPLACE TABLE raw_telemetry AS 
        SELECT * FROM read_json_auto('s3://telemetry-raw-bucket/raw_flights/*.json');
    """)
    
    return con

def run_transformations_pipeline(con):
    """FASE 2: Transformación por Capas (Arquitectura de Datos Medallón)"""
    print("Procesando Capa Plata (Staging) - Limpieza de datos sucios")
    
    con.execute("""
        CREATE OR REPLACE TABLE stg_telemetry AS
        SELECT 
            timestamp::TIMESTAMP as timestamp,
            flight_id,
            altitude,
            airspeed,
            strain_sensor_1,
            strain_sensor_2,
            CASE 
                WHEN strain_sensor_3 IS NULL THEN (strain_sensor_1 + strain_sensor_2) / 2
                ELSE strain_sensor_3
            END as strain_sensor_3,
            strain_sensor_4,
            CASE 
                WHEN REPLACE(vibration_g::VARCHAR, chr(34), '') = 'ERR_TIMEOUT' THEN 0.0
                WHEN REPLACE(vibration_g::VARCHAR, chr(34), '') = '' THEN 0.0
                ELSE REPLACE(vibration_g::VARCHAR, chr(34), '')::FLOAT
            END as vibration_g,
            thermal_gradient,
            cycles_count
        FROM raw_telemetry;
    """)
    print("Capa Plata completada con éxito.")

    print("Procesando Capa Oro (Marts) - Creando variables para la Inteligencia Artificial")
    con.execute("""
        CREATE OR REPLACE TABLE mart_predicted_features AS
        SELECT 
            *,
            (strain_sensor_1 + strain_sensor_2 + strain_sensor_3 + strain_sensor_4) / 4 as avg_strain,
            CASE 
                WHEN cycles_count > 15 OR vibration_g > 1.0 THEN 1
                ELSE 0
            END as critical_fatiga_target
        FROM stg_telemetry;
    """)
    print("Capa Oro completada.")

def train_compare_and_save_models():
    """FASE 3: Entrenamiento, Comparativa y Exportación de Modelos de IA"""
    print("Extrayendo datos de la Capa Oro para la fase predictiva")
    con = duckdb.connect(DB_FILE)
    df = con.execute("SELECT * FROM mart_predicted_features").df()
    con.close()
    
    features = [
        'altitude', 'airspeed', 'strain_sensor_1', 'strain_sensor_2', 
        'strain_sensor_3', 'strain_sensor_4', 'vibration_g', 
        'thermal_gradient', 'avg_strain'
    ]
    
    X = df[features]
    y = df['critical_fatiga_target']
    
    if len(np.unique(y)) < 2:
        print("Aviso: Los datos siguen teniendo una sola clase. Ajustando umbral alternativo internamente...")
        y = (X['vibration_g'] > X['vibration_g'].median()).astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Escalado de datos
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    print("Entrenando Modelo 1: Random Forest (Bosque Aleatorio)")
    model_rf = RandomForestClassifier(n_estimators=100, random_state=42)
    model_rf.fit(X_train, y_train)
    acc_rf = accuracy_score(y_test, model_rf.predict(X_test))
    
    print("Entrenando Modelo 2: Logistic Regression (Regresión Logística)")
    model_lr = LogisticRegression(max_iter=1000, random_state=42)
    model_lr.fit(X_train_scaled, y_train)
    acc_lr = accuracy_score(y_test, model_lr.predict(X_test_scaled))
    
    print("\n=======================================================")
    print("TABLA COMPARATIVA DE MODELOS PREDICTIVOS")
    print("=======================================================")
    print(f"Algoritmo 1 - Random Forest:       {acc_rf * 100:.2f}% de precisión")
    print(f"Algoritmo 2 - Regresión Logística: {acc_lr * 100:.2f}% de precisión")
    print("=======================================================")

    # EXPORTACIÓN: Creamos una carpeta para los modelos si no existe y los guardamos
    print("\nExportando el modelo ganador y los artefactos de ingeniería...")
    os.makedirs("models", exist_ok=True)
    
    # Guardamos el Random Forest (Ganador)
    joblib.dump(model_rf, "models/aerospace_random_forest.pkl")
    # Guardamos el Escalador (Obligatorio para transformar datos futuros)
    joblib.dump(scaler, "models/aerospace_scaler.pkl")
    
    print("Modelos guardados correctamente en la carpeta /models")

if __name__ == "__main__":
    try:
        connection = setup_duckdb_and_ingest()
        run_transformations_pipeline(connection)
        connection.close()
        print("Pipeline de Datos finalizado con éxito.")
        
        # Lanzamos el proceso completo de IA con guardado físico
        train_compare_and_save_models()
        
    except Exception as e:
        print(f"Ha ocurrido un error inesperado durante el pipeline: {e}")