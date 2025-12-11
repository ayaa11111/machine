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
    risk_score = data.mean_radius
    
    max_score = 43.0
    prob = min(risk_score / max_score, 1.0)
    
    if prob < 0.3:
        label = "Low"
        advice = "Risque faible. Continuez à surveiller et consultez si vous remarquez des changements."
    elif prob < 0.6:
        label = "Medium"
        advice = "Risque modéré. Il serait prudent de consulter un médecin pour un examen."
    else:
        label = "High"
        advice = "Risque élevé. Consultez un médecin rapidement pour un examen approfondi."

    return {"probability": round(prob, 3), "label": label, "advice": advice}


@app.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest):
    session_id = data.session_id
    message = data.message.lower().strip()
    
    if session_id not in sessions:
        sessions[session_id] = {
            "step": 0,
            "age": None,
            "hereditary": None,
            "mass_present": None,
            "pain": None,
            "nipple_discharge": None,
            "skin_changes": None,
            "mean_radius": 15.0
        }
    
    session = sessions[session_id]
    step = session["step"]
    
    if step == 0:
        session["step"] = 1
        return ChatResponse(reply="Bonjour ! Je vais vous poser quelques questions pour évaluer votre risque. Quel est votre âge ?")
    
    elif step == 1:
        try:
            age = int(''.join(filter(str.isdigit, message)))
            session["age"] = age
            session["step"] = 2
            return ChatResponse(reply="Avez-vous des antécédents familiaux de cancer du sein (mère, sœur, grand-mère) ? (oui/non)")
        except:
            return ChatResponse(reply="Je n'ai pas compris. Pouvez-vous indiquer votre âge en chiffres ?")
    
    elif step == 2:
        if "oui" in message:
            session["hereditary"] = 1
        elif "non" in message:
            session["hereditary"] = 0
        else:
            return ChatResponse(reply="Répondez par 'oui' ou 'non' svp.")
        session["step"] = 3
        return ChatResponse(reply="Avez-vous remarqué une masse, une boule ou un épaississement au niveau du sein ? (oui/non)")
    
    elif step == 3:
        if "oui" in message:
            session["mass_present"] = 1
        elif "non" in message:
            session["mass_present"] = 0
        else:
            return ChatResponse(reply="Répondez par 'oui' ou 'non' svp.")
        session["step"] = 4
        return ChatResponse(reply="Ressentez-vous une douleur au niveau du sein ? (oui/non)")
    
    elif step == 4:
        if "oui" in message:
            session["pain"] = 1
        elif "non" in message:
            session["pain"] = 0
        else:
            return ChatResponse(reply="Répondez par 'oui' ou 'non' svp.")
        session["step"] = 5
        return ChatResponse(reply="Avez-vous remarqué un écoulement au niveau du mamelon ? (oui/non)")
    
    elif step == 5:
        if "oui" in message:
            session["nipple_discharge"] = 1
        elif "non" in message:
            session["nipple_discharge"] = 0
        else:
            return ChatResponse(reply="Répondez par 'oui' ou 'non' svp.")
        session["step"] = 6
        return ChatResponse(reply="Avez-vous observé des changements de la peau du sein (rougeur, peau d'orange, rétraction) ? (oui/non)")
    
    elif step == 6:
        if "oui" in message:
            session["skin_changes"] = 1
        elif "non" in message:
            session["skin_changes"] = 0
        else:
            return ChatResponse(reply="Répondez par 'oui' ou 'non' svp.")
        
        risk_score = 10.0
        if session["age"] and session["age"] > 50:
            risk_score += 5
        if session["hereditary"] == 1:
            risk_score += 8
        if session["mass_present"] == 1:
            risk_score += 7
        if session["pain"] == 1:
            risk_score += 2
        if session["nipple_discharge"] == 1:
            risk_score += 5
        if session["skin_changes"] == 1:
            risk_score += 6
        
        session["mean_radius"] = risk_score
        
        payload = {
            "age": session["age"],
            "mass_present": session["mass_present"] or 0,
            "mean_radius": session["mean_radius"]
        }
        
        sessions[session_id] = {
            "step": 0, "age": None, "hereditary": None, "mass_present": None,
            "pain": None, "nipple_discharge": None, "skin_changes": None, "mean_radius": 15.0
        }
        
        return ChatResponse(
            reply="Merci pour vos réponses. Je calcule maintenant votre niveau de risque...",
            ask_for_predict=True,
            predict_payload=payload
        )
    
    return ChatResponse(reply="Tapez n'importe quoi pour commencer l'évaluation.")
