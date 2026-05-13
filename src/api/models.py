from sqlalchemy import Column, Integer, Float, String, DateTime
from datetime import datetime
from .database import Base

class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # المدخلات الأساسية (ممكن نختار أهمهم للتخزين أو كلهم)
    tenure = Column(Float)
    monthly_charges = Column(Float)
    contract_type = Column(String)
    
    # النتائج
    probability = Column(Float)
    risk_label = Column(String)
    prediction = Column(Integer) # 0 or 1