# AI-Based Smart Parking Management System

An intelligent parking solution featuring Automatic Number Plate Recognition (ANPR), ML-based occupancy forecasting, and integrated payments.

## 🚀 Overview

This project consists of:
1.  **Django Backend**: REST API for parking management, AI processing, and analytics.
2.  **React Frontend**: Modern dashboard with real-time stats, interactive parking grid, and analytics charts.
3.  **AI Module**: ANPR pipeline using YOLOv8 + EasyOCR.
4.  **Analytics Module**: Predictive model using scikit-learn (RandomForest) for occupancy and revenue forecasting.
5.  **Payment Gateway**: Integrated Razorpay for automated billing.

## 📁 Project Structure

```text
car_park_ai/
├── backend/                # Django Project
│   ├── parking/           # Core parking logic & slots
│   ├── payments/          # Razorpay integration
│   ├── ai_module/         # ANPR (YOLOv8 + EasyOCR)
│   ├── analytics/         # ML Predictions & Forecasts
│   └── smart_parking/      # Project configuration
└── frontend/               # React + Vite Project
    ├── src/pages/         # Dashboard, Entry, Exit, Analytics
    ├── src/api.js         # API integration
    └── src/index.css      # Premium dark-theme styles
```

## 🛠️ Installation & Setup

### Backend Setup
1.  **Navigate to backend**: `cd backend`
2.  **Create Virtual Environment**: `python -m venv venv`
3.  **Activate Venv**: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
4.  **Install Dependencies**: `pip install -r requirements.txt`
5.  **Initialize Database**:
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    python manage.py init_slots  # Initializes 100 parking slots
    ```
6.  **Run Server**: `python manage.py runserver 8001`

### Frontend Setup
1.  **Navigate to frontend**: `cd frontend`
2.  **Install Dependencies**: `npm install`
3.  **Run Dev Server**: `npm run dev`
4.  **Access**: Open [http://localhost:5173](http://localhost:5173)

## 🔑 Environment Configuration
Create a `.env` file in `backend/` (see `.env.example`):
- `RAZORPAY_KEY_ID`: Your Razorpay test key
- `RAZORPAY_KEY_SECRET`: Your Razorpay secret
- `TOTAL_PARKING_SLOTS`: Default is 100
- `PARKING_RATE_PER_HOUR`: Default is 20

## 🤖 AI & ML Details
- **ANPR**: Uses YOLOv8 for plate detection and EasyOCR for text extraction. Lazy-loading implemented for performance.
- **Predictions**: RandomForestRegressor trained on synthetic historical patterns. Models are auto-generated on first run.

## 📄 License
MIT
