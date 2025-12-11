from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import joblib
import numpy as np

app = FastAPI()

# Charger modèle
artifact = joblib.load("model (1).joblib")
model = artifact["model"]
scaler = artifact["scaler"]

# Stockage des sessions en mémoire
sessions: Dict[str, Dict[str, Any]] = {}


# Schéma des données envoyées par le frontend
class PredictRequest(BaseModel):
    age: int
    mass_present: int
    mean_radius: float


class PredictResponse(BaseModel):
    probability: float
    label: str
    advice: str


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    ask_for_predict: bool = False
    predict_payload: Optional[Dict[str, Any]] = None


@app.get("/")
def home():
    return FileResponse("INDEX.HTML")


@app.get("/script.js")
def script():
    return FileResponse("script.js", media_type="application/javascript")


@app.post("/predict", response_model=PredictResponse)
def predict(data: PredictRequest):
    # vecteur simplifié pour la démonstration
    x = np.zeros(model.n_features_in_)
    x[0] = data.mean_radius

    x_scaled = scaler.transform([x])
    prob = float(model.predict_proba(x_scaled)[0][1])
    label = "High" if prob > 0.5 else "Low"

    advice = ("Risque élevé, consultez un médecin rapidement."
              if label == "High" else
              "Risque faible, surveillez et consultez si ça évolue.")

    return {"probability": prob, "label": label, "advice": advice}


@app.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest):
    session_id = data.session_id
    message = data.message.lower().strip()
    
    if session_id not in sessions:
        sessions[session_id] = {"step": 0, "age": None, "mass_present": None, "mean_radius": None}
    
    session = sessions[session_id]
    step = session["step"]
    
    if step == 0:
        session["step"] = 1
        return ChatResponse(reply="Quel est votre âge ?")
    
    elif step == 1:
        try:
            age = int(''.join(filter(str.isdigit, message)))
            session["age"] = age
            session["step"] = 2
            return ChatResponse(reply="Avez-vous remarqué une masse ou une boule au niveau du sein ? (oui/non)")
        except:
            return ChatResponse(reply="Je n'ai pas compris. Pouvez-vous indiquer votre âge en chiffres ?")
    
    elif step == 2:
        if "oui" in message:
            session["mass_present"] = 1
        elif "non" in message:
            session["mass_present"] = 0
        else:
            return ChatResponse(reply="Répondez par 'oui' ou 'non' svp.")
        session["step"] = 3
        return ChatResponse(reply="Quelle est la taille moyenne du rayon de la masse (en mm) ? Si vous ne savez pas, indiquez une estimation entre 10 et 30.")
    
    elif step == 3:
        try:
            radius = float(''.join(c for c in message if c.isdigit() or c == '.'))
            session["mean_radius"] = radius
            session["step"] = 0
            
            payload = {
                "age": session["age"],
                "mass_present": session["mass_present"],
                "mean_radius": session["mean_radius"]
            }
            
            sessions[session_id] = {"step": 0, "age": None, "mass_present": None, "mean_radius": None}
            
            return ChatResponse(
                reply="Merci pour ces informations. Je calcule votre risque...",
                ask_for_predict=True,
                predict_payload=payload
            )
        except:
            return ChatResponse(reply="Je n'ai pas compris. Indiquez un nombre (ex: 15 ou 20.5).")
    
    return ChatResponse(reply="Tapez 'start' pour recommencer.")
