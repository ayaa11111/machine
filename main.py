from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import joblib
import numpy as np

app = FastAPI()

# Charger modèle
artifact = joblib.load("model (1).joblib")
model = artifact["model"]
scaler = artifact["scaler"]


# Schéma des données envoyées par le frontend
class PredictRequest(BaseModel):
    age: int
    mass_present: int
    mean_radius: float


class PredictResponse(BaseModel):
    probability: float
    label: str
    advice: str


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
