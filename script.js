// script.js
// URL de ton backend (Replit ou local). Remplace par ton URL Replit si besoin.
const BASE_URL = "https://ton-repl-name.repl.co"; // <-- remplace par ton URL Replit ou http://localhost:8000

const chatEl = document.getElementById('chat');
const inputEl = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');

// Utilitaire pour afficher message
function addMessage(who, text) {
  const div = document.createElement('div');
  div.className = who === 'user' ? 'user' : 'bot';
  div.textContent = (who === 'user' ? 'Vous: ' : 'Bot: ') + text;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

// ID de session simple (peut être stocké dans localStorage)
let sessionId = localStorage.getItem('sessionId');
if (!sessionId) {
  sessionId = 's' + Math.random().toString(36).slice(2,10);
  localStorage.setItem('sessionId', sessionId);
}

// Envoi d'un message au backend /chat
async function sendToChatBackend(text) {
  addMessage('user', text);
  try {
    const res = await fetch(`${BASE_URL}/chat`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ session_id: sessionId, message: text })
    });
    const data = await res.json();
    // backend renvoie { reply: "...", ask_for_predict: true/false, predict_payload: {..} }
    if (data.reply) addMessage('bot', data.reply);
    // Si backend dit qu'on a assez d'infos pour prédiction, appeler /predict
    if (data.ask_for_predict && data.predict_payload) {
      addMessage('bot', "Je vais estimer le risque maintenant...");
      const pred = await callPredict(data.predict_payload);
      addMessage('bot', `Risque estimé: ${(pred.probability*100).toFixed(1)}% — ${pred.label}. Conseil: ${pred.advice}`);
    }
  } catch (err) {
    addMessage('bot', "Erreur de connexion au serveur : " + err.message);
  }
}

// Appeler endpoint /predict (optionnel, peut être appelé directement par backend aussi)
async function callPredict(payload) {
  try {
    const res = await fetch(`${BASE_URL}/predict`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    return await res.json();
  } catch (err) {
    return {probability:0, label:"Error", advice:"Impossible de contacter le serveur."};
  }
}

// gestion du bouton
sendBtn.addEventListener('click', () => {
  const text = inputEl.value.trim();
  if (!text) return;
  inputEl.value = '';
  sendToChatBackend(text);
});

// envoi avec Enter
inputEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') { sendBtn.click(); }
});

// message d'accueil
addMessage('bot', "Bonjour — décrivez brièvement votre symptôme (ex: 'J'ai une douleur au sein').");
