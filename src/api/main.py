from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
from fastapi import FastAPI, HTTPException, UploadFile, File # أضف UploadFile و File
import io
from fastapi import FastAPI, Depends # ضيف Depends
from sqlalchemy.orm import Session
from . import models, database # استدعاء الملفات الجديدة
from .chatbot import router as chatbot_router  # ✅ Chatbot Router
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import os
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app_log.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Telco Churn Prediction API",
    description="Professional End-to-End API for predicting customer churn.",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ده اللي بيخلي الموبايل يعرف يكلم اللاب توب
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # يسمح باستقبال الطلبات من أي مكان، يمكنك تخصيصها لاحقاً
    allow_credentials=True,
    allow_methods=["*"], # يسمح بجميع أنواع الطلبات (GET, POST, الخ)
    allow_headers=["*"], # يسمح بجميع الـ Headers
)

# إنشاء الجداول في قاعدة البيانات أول ما السيرفر يفتح
models.Base.metadata.create_all(bind=database.engine)

# ✅ تسجيل Chatbot Router
app.include_router(chatbot_router, tags=["Chatbot"])

# مسارات الموديل والـ Scaler
MODEL_PATH = os.path.join("models", "best_model.pkl")
SCALER_PATH = os.path.join("models", "scaler.pkl")

# تحميل الموديل والـ Scaler
model, scaler = None, None
try:
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        print("✅ Models loaded successfully.")
    else:
        print("⚠️ Warning: Model or Scaler file not found.")
except Exception as e:
    print(f"❌ Error loading models: {e}")


# ============================================================
# ✅ FIX: Churn Risk Classification Function
# ============================================================
def classify_churn_risk(probability: float) -> tuple:
    """
    Classify customer churn risk based on probability.

    Thresholds:
        < 20%  → Loyal Customer  🟢
        20-50% → At Risk         ⚠️
        >= 50% → High Churn Risk 🔴
    """
    if probability < 0.20:
        return (
            "Loyal Customer 🟢",
            "Customer is stable. Good candidate for cross-selling new services or premium bundles."
        )
    elif probability < 0.50:
        return (
            "At Risk ⚠️",
            "Customer showing churn signals. Consider a retention offer or loyalty discount."
        )
    else:
        return (
            "High Churn Risk 🔴",
            "Urgent intervention needed. Offer significant discount or personalized loyalty program."
        )


# تعريف هيكل البيانات بنفس أسماء الأعمدة في CSV
class CustomerFeatures(BaseModel):
    Gender: int = Field(alias="Gender")
    Senior_Citizen: int = Field(alias="Senior Citizen")
    Tenure_Months: float = Field(alias="Tenure Months")
    Phone_Service: int = Field(alias="Phone Service")
    Paperless_Billing: int = Field(alias="Paperless Billing")
    Monthly_Charges: float = Field(alias="Monthly Charges")
    Total_Charges: float = Field(alias="Total Charges")
    Multiple_Lines_Yes: int = Field(alias="Multiple Lines_Yes")
    Internet_Service_Fiber_optic: int = Field(alias="Internet Service_Fiber optic")
    Internet_Service_No: int = Field(alias="Internet Service_No")
    Online_Security_Yes: int = Field(alias="Online Security_Yes")
    Online_Backup_Yes: int = Field(alias="Online Backup_Yes")
    Device_Protection_Yes: int = Field(alias="Device Protection_Yes")
    Tech_Support_Yes: int = Field(alias="Tech Support_Yes")
    Streaming_TV_Yes: int = Field(alias="Streaming TV_Yes")
    Streaming_Movies_Yes: int = Field(alias="Streaming Movies_Yes")
    Contract_One_year: int = Field(alias="Contract_One year")
    Contract_Two_year: int = Field(alias="Contract_Two year")
    Payment_Method_Credit_card_automatic: int = Field(alias="Payment Method_Credit card (automatic)")
    Payment_Method_Electronic_check: int = Field(alias="Payment Method_Electronic check")
    Payment_Method_Mailed_check: int = Field(alias="Payment Method_Mailed check")
    Total_Additional_Services: float = Field(alias="Total_Additional_Services")
    High_Risk_Customer: int = Field(alias="High_Risk_Customer")
    Is_Family: int = Field(alias="Is_Family")

app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")
@app.get("/")
def home():
    # FileResponse بتبعت ملف الـ HTML للمتصفح عشان يعرضه
    return FileResponse("frontend/dashboard.html")

@app.get("/{page_name}.html")
async def get_html_page(page_name: str):
    # بياخد اسم الصفحة اللي دوستِ عليها ويفتحها من فولدر frontend
    file_path = f"frontend/{page_name}.html"
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Page not found")

@app.get("/history")
def get_history(db: Session = Depends(database.get_db)):
    return db.query(models.PredictionHistory).order_by(models.PredictionHistory.timestamp.desc()).all()


@app.post("/predict")
def predict_churn(data: CustomerFeatures, db: Session = Depends(database.get_db)):
    # 1. التحقق من تحميل الموديل والـ Scaler
    if model is None or scaler is None:
        logger.critical("Model or Scaler not found in memory!")
        raise HTTPException(status_code=500, detail="Machine Learning models are not initialized.")

    start_time = time.time()

    try:
        # 2. تحويل البيانات القادمة من اليوزر لـ DataFrame
        input_dict = data.dict(by_alias=True)
        input_df = pd.DataFrame([input_dict])

        # 3. ترتيب الأعمدة (ضمان التوافق مع التدريب)
        columns_order = [
            'Gender', 'Senior Citizen', 'Tenure Months', 'Phone Service',
            'Paperless Billing', 'Monthly Charges', 'Total Charges',
            'Multiple Lines_Yes', 'Internet Service_Fiber optic', 'Internet Service_No',
            'Online Security_Yes', 'Online Backup_Yes', 'Device Protection_Yes',
            'Tech Support_Yes', 'Streaming TV_Yes', 'Streaming Movies_Yes',
            'Contract_One year', 'Contract_Two year',
            'Payment Method_Credit card (automatic)', 'Payment Method_Electronic check',
            'Payment Method_Mailed check', 'Total_Additional_Services',
            'High_Risk_Customer', 'Is_Family'
        ]

        missing_cols = set(columns_order) - set(input_df.columns)
        if missing_cols:
            logger.warning(f"Missing columns in request: {missing_cols}")

        input_df = input_df[columns_order]

        # 4. Scaling
        scaled_features = scaler.transform(input_df)

        # 5. التنبؤ وحساب الاحتمالية
        churn_prob = float(model.predict_proba(scaled_features)[:, 1][0])

        # ✅ FIX: استخدام threshold = 0.3 (consistent مع التدريب)
        PREDICTION_THRESHOLD = 0.3
        prediction = int(churn_prob >= PREDICTION_THRESHOLD)

        # ✅ FIX: تصنيف مستوى الخطر بشكل صحيح
        risk_label, business_advice = classify_churn_risk(churn_prob)

        end_time = time.time()
        process_time = round(end_time - start_time, 4)

        logger.info(
            f"Prediction: {prediction} | Probability: {churn_prob:.4f} | "
            f"Label: {risk_label} | Time: {process_time}s"
        )
        
        new_record = models.PredictionHistory(
        tenure=data.Tenure_Months,
        monthly_charges=data.Monthly_Charges,
        contract_type="One year" if data.Contract_One_year else ("Two year" if data.Contract_Two_year else "Month-to-month"),
        probability=round(churn_prob, 4),
        risk_label=risk_label,
        prediction=prediction
        )
    
        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return {
            "prediction": prediction,
            "churn_probability": round(churn_prob, 4),
            "risk_label": risk_label,          # ✅ جديد
            "business_advice": business_advice, # ✅ جديد
            "processing_time_sec": process_time,
            "status": "Success"
        }

    except ValueError as ve:
        logger.error(f"Value Error: {str(ve)}")
        raise HTTPException(status_code=422, detail="Data inconsistency error.")

    except Exception as e:
        logger.error(f"Unexpected error during prediction: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="An internal error occurred while processing the prediction.")

@app.post("/predict_bulk")
async def predict_bulk(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="الرجاء رفع ملف بصيغة CSV فقط.")

    try:
        # قراءة الملف
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))

        # ترتيب الأعمدة زي ما الموديل متدرب
        columns_order = [
            'Gender', 'Senior Citizen', 'Tenure Months', 'Phone Service',
            'Paperless Billing', 'Monthly Charges', 'Total Charges',
            'Multiple Lines_Yes', 'Internet Service_Fiber optic', 'Internet Service_No',
            'Online Security_Yes', 'Online Backup_Yes', 'Device Protection_Yes',
            'Tech Support_Yes', 'Streaming TV_Yes', 'Streaming Movies_Yes',
            'Contract_One year', 'Contract_Two year',
            'Payment Method_Credit card (automatic)', 'Payment Method_Electronic check',
            'Payment Method_Mailed check', 'Total_Additional_Services',
            'High_Risk_Customer', 'Is_Family'
        ]
        
        # فلترة الأعمدة المطلوبة بس
        input_data = df[columns_order]
        
        # Scaling
        scaled_features = scaler.transform(input_data)

        # التوقع
        probabilities = model.predict_proba(scaled_features)[:, 1]
        
        # تقسيم الفئات (نفس الأرقام اللي اعتمدناها في التوقع الفردي)
        loyal_count = int(np.sum(probabilities < 0.20))
        at_risk_count = int(np.sum((probabilities >= 0.20) & (probabilities < 0.50)))
        high_risk_count = int(np.sum(probabilities >= 0.50))

        return {
            "total_customers": len(df),
            "loyal_count": loyal_count,
            "at_risk_count": at_risk_count,
            "high_risk_count": high_risk_count,
            "status": "Success"
        }
    except Exception as e:
        logger.error(f"Error in bulk prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="حدث خطأ أثناء معالجة الملف تأكد من مطابقة الأعمدة.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)