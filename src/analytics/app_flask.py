import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify

# Inicializamos la aplicación Flask
app = Flask(__name__)

# Definimos las rutas físicas de los archivos que guardamos antes
MODEL_PATH = "models/aerospace_random_forest.pkl"
SCALER_PATH = "models/aerospace_scaler.pkl"

# Cargamos el modelo y el escalador al arrancar el servidor
# Si no existen, avisamos al usuario de que debe entrenar primero
if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print("Modelo de Inteligencia Artificial cargado correctamente y listo para predecir.")
else:
    model = None
    scaler = None
    print("Aviso: No se encontraron los archivos del modelo. Ejecuta primero train_model.py")

@app.route('/predict', methods=['POST'])
def predict():
    """Ruta para recibir datos de telemetría y devolver la predicción de fatiga"""
    if model is None or scaler is None:
        return jsonify({"error": "El modelo no está entrenado o no se encuentra disponible"}), 500

    try:
        # Recuperamos el JSON que nos envía el cliente con los datos de los sensores
        data = request.get_json()
        
        # Convertimos los datos recibidos en un DataFrame de Pandas con el orden exacto de variables
        input_data = pd.DataFrame([{
            'altitude': data['altitude'],
            'airspeed': data['airspeed'],
            'strain_sensor_1': data['strain_sensor_1'],
            'strain_sensor_2': data['strain_sensor_2'],
            'strain_sensor_3': data['strain_sensor_3'],
            'strain_sensor_4': data['strain_sensor_4'],
            'vibration_g': data['vibration_g'],
            'thermal_gradient': data['thermal_gradient'],
            'avg_strain': (data['strain_sensor_1'] + data['strain_sensor_2'] + data['strain_sensor_3'] + data['strain_sensor_4']) / 4
        }])
        
        # Ejecutamos la predicción con nuestro modelo de Random Forest
        prediction = model.predict(input_data)[0]
        
        # Traducimos el resultado numérico (0 o 1) a un mensaje comprensible
        resultado_texto = "Riesgo de Fatiga Estructural Detectado" if prediction == 1 else "Estructura Estable / Vuelo Seguro"
        
        # Devolvemos la respuesta en formato JSON
        return jsonify({
            "status": "success",
            "prediction_code": int(prediction),
            "diagnostic": resultado_texto
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": f"Error al procesar los datos: {str(e)}"}), 400

if __name__ == '__main__':
    # Arrancamos el servidor en el puerto 5000 de forma local
    app.run(host='0.0.0.0', port=5000, debug=True)