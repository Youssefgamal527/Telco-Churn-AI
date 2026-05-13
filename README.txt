==================================================
        📉 TELCO CUSTOMER CHURN PREDICTOR
==================================================

An End-to-End Machine Learning system designed to predict customer churn in the telecommunications sector. This application provides real-time predictions, bulk CSV processing, an interactive data dashboard, and a prediction history log powered by a lightweight SQLite database.

--------------------------------------------------
🚀 KEY FEATURES
--------------------------------------------------
* Single Customer Analysis: A sleek, intuitive user interface to input customer demographics, billing, and service details for real-time churn probability.
* Bulk Prediction (CSV Upload): Drag-and-drop functionality to upload a dataset and instantly analyze hundreds of customers, categorizing them into Loyal, At Risk, and High Risk.
* Data Insights Dashboard: An exploratory data analysis (EDA) page showcasing the training dataset's patterns using Matplotlib and Seaborn visualizations.
* Prediction History System: Automatically logs all single predictions into an SQLite database, accessible via a dedicated History UI for continuous tracking.
* Fast & Scalable API: Built with FastAPI for lightning-fast backend inference and data processing.

--------------------------------------------------
🛠️ TECH STACK
--------------------------------------------------
Machine Learning & Data Science:
- scikit-learn: Model training, scaling, and inference.
- pandas & numpy: Data manipulation and preprocessing.
- matplotlib & seaborn: Data visualization for the dashboard.
- joblib: Model serialization.

Backend & API:
- FastAPI: High-performance RESTful API framework.
- uvicorn: ASGI server.
- SQLAlchemy & SQLite: ORM and database for storing prediction history.

Frontend:
- HTML5, CSS3 (Custom Dark Theme), Vanilla JavaScript.
- Fetch API for seamless async communication with the backend.

--------------------------------------------------
📁 PROJECT STRUCTURE
--------------------------------------------------
📦 Telco-Churn-Predictor
 |- 📂 assets/                 # Generated dashboard charts
 |- 📂 models/                 # Serialized ML models (best_model.pkl, scaler.pkl)
 |- 📜 app.html                # Main predictor interface (Single & Bulk)
 |- 📜 dashboard.html          # Data Insights Dashboard UI
 |- 📜 history.html            # Prediction History UI
 |- 📜 main.py                 # FastAPI application and endpoints
 |- 📜 database.py             # SQLAlchemy configuration and engine
 |- 📜 models.py               # Database schemas and tables
 |- 📜 generate_dashboard_plots.py # Script to generate EDA visuals
 |- 📜 requirements.txt        # Python dependencies
 |- 📜 README.txt              # This file

--------------------------------------------------
⚙️ INSTALLATION & SETUP
--------------------------------------------------
1. Clone the repository:
   git clone https://github.com/yourusername/telco-churn-predictor.git
   cd telco-churn-predictor

2. Create a virtual environment:
   python -m venv venv
   source venv/bin/activate  (On Windows: venv\Scripts\activate)

3. Install dependencies:
   pip install -r requirements.txt

4. Generate Dashboard Assets:
   python generate_dashboard_plots.py

5. Start the Backend Server:
   uvicorn main:app --reload

6. Launch the Frontend:
   Open app.html in your browser or via VS Code Live Server.

--------------------------------------------------
📡 API ENDPOINTS
--------------------------------------------------
* GET /        : Health check.
* POST /predict : JSON payload for single customer. Logs to DB.
* POST /predict_bulk : CSV file upload for multiple records.
* GET /history : Retrieves prediction history from SQLite.

--------------------------------------------------
👨‍💻 AUTHOR
--------------------------------------------------
Youssef Gamal - Rawda Elsayed
Machine Learning & Data Science Enthusiast
==================================================