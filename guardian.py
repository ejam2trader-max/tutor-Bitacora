import time
import psutil
import webbrowser
import tkinter as tk
from tkinter import messagebox
import firebase_admin
from firebase_admin import credentials, firestore

# --- CONFIGURACIÓN ESTRICTA ---
ROOM_ID = "8uyj1ci8qm"
PROCESS_NAME = "terminal64.exe"
URL_BITACORA = f"https://station-trading-grace.web.app/?room={ROOM_ID}"

# Inicialización de Firebase
try:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    db = firestore.client()
except Exception as e:
    print(f"Error cargando credenciales. Asegúrate de tener el archivo serviceAccountKey.json: {e}")
    exit()

def test_el_salio():
    """El ritual prefrontal obligatorio"""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    
    preguntas = [
        "¿He revisado el contexto macro y acepto el riesgo sin apego?",
        "¿Mi estado emocional es neutral (sin euforia ni revancha)?",
        "¿Me comprometo a obedecer el límite del sistema hoy?"
    ]
    
    for p in preguntas:
        if not messagebox.askyesno("Protocolo El Salio", p):
            messagebox.showwarning("Acceso Denegado", "Vuelve cuando estés regulado, pastor.")
            return False
    return True

def matar_mt5():
    """Ejecutor implacable"""
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] == PROCESS_NAME:
            proc.kill()
            print(f"[{time.strftime('%H:%M:%S')}] MT5 cerrado por protocolo de seguridad.")

def monitor_loop():
    print("🛡️ Guardián TutorGrace Activo...")
    test_aprobado = False
    doc_ref = db.collection('rooms').document(ROOM_ID).collection('config').document('lockdown')
    
    while True:
        try:
            doc = doc_ref.get()
            lockdown_activo = False
            
            if doc.exists:
                data = doc.to_dict()
                if data.get('active'):
                    if time.time() * 1000 < data.get('unlock_at', 0):
                        lockdown_activo = True
                    else:
                        # El tiempo pasó, liberamos la cuenta
                        doc_ref.update({'active': False})
            
            mt5_corriendo = any(p.name() == PROCESS_NAME for p in psutil.process_iter(['name']))
            
            if lockdown_activo and mt5_corriendo:
                matar_mt5()
                
            elif mt5_corriendo and not test_aprobado:
                matar_mt5()
                if test_el_salio():
                    test_aprobado = True
                    webbrowser.open(URL_BITACORA)
                    print("Test aprobado. Puedes operar.")
                    
        except Exception as e:
            print(f"Error de conexión: {e}")
            
        time.sleep(3) # Vigila cada 3 segundos

if __name__ == "__main__":
    monitor_loop()
