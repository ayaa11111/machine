# Breast Cancer Risk Prediction API

## Overview

This project is a medical risk assessment application that predicts breast cancer risk using machine learning. It consists of a FastAPI backend that serves a pre-trained ML model and a JavaScript frontend that provides a chatbot interface for collecting patient information and displaying predictions.

The system uses a scikit-learn model (loaded via joblib) with a scaler for feature normalization to predict cancer risk probability based on patient data including age, mass presence, and mean radius measurements.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: FastAPI (Python) - chosen for its async capabilities, automatic OpenAPI documentation, and Pydantic integration for request validation
- **ML Model Serving**: Pre-trained scikit-learn model loaded via joblib at startup
  - Model artifact includes both the classifier and scaler in a single `.joblib` file
  - Feature scaling applied before prediction using the bundled scaler
- **API Design**: RESTful endpoints with Pydantic models for request/response validation
  - `GET /` - Health check endpoint
  - `POST /predict` - Main prediction endpoint accepting patient data

### Frontend Architecture
- **Technology**: Vanilla JavaScript with a chatbot-style interface
- **Session Management**: Client-generated session IDs stored in localStorage for conversation continuity
- **Communication Pattern**: 
  - Two-step flow: `/chat` endpoint for conversational data collection, `/predict` for risk assessment
  - Backend can signal when enough data is collected via `ask_for_predict` flag

### Data Flow
1. User interacts with chatbot interface
2. Frontend sends messages to `/chat` endpoint with session context
3. Backend collects patient information through conversation
4. When sufficient data gathered, backend signals frontend to call `/predict`
5. Prediction returned with probability, risk label, and medical advice

### Model Input/Output
- **Input Features**: Currently uses `mean_radius` as primary feature (simplified demo)
- **Output**: Probability score (0-1), risk label (High/Low with 0.5 threshold), and localized advice in French

## External Dependencies

### Python Dependencies
- **FastAPI**: Web framework for API endpoints
- **Pydantic**: Data validation and serialization
- **joblib**: ML model serialization/deserialization
- **NumPy**: Numerical operations for feature vector handling
- **scikit-learn** (implicit): Required for model inference (StandardScaler, classifier)

### ML Model Artifact
- **File**: `model (1).joblib` - Pre-trained model bundle containing:
  - Trained classifier with `predict_proba` method
  - Fitted `StandardScaler` for feature normalization

### Frontend Dependencies
- No external libraries - uses native Fetch API and DOM manipulation
- Requires CORS configuration on backend if hosted on different domain

### Deployment Considerations
- Backend expects model file in root directory
- Frontend requires `BASE_URL` configuration to point to deployed backend URL
- CORS middleware may need to be added for cross-origin frontend requests