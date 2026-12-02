
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class UnifiedRecord(db.Model):
    __tablename__ = "unified_records"
    id = db.Column(db.Integer, primary_key=True)
    source_type = db.Column(db.String(30), nullable=False, index=True)
    source_record_id = db.Column(db.String(50))
    sku_id = db.Column(db.String(50), index=True)
    sku_name = db.Column(db.String(255))
    quantity = db.Column(db.Integer)
    unit_price = db.Column(db.Float)
    total_price = db.Column(db.Float)
    currency = db.Column(db.String(10))
    status = db.Column(db.String(30))
    transaction_date = db.Column(db.String(50))
    raw_payload_hash = db.Column(db.String(64), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id, "source_type": self.source_type,
            "source_record_id": self.source_record_id, "sku_id": self.sku_id,
            "sku_name": self.sku_name, "quantity": self.quantity,
            "unit_price": self.unit_price, "total_price": self.total_price,
            "currency": self.currency, "status": self.status,
            "transaction_date": self.transaction_date,
            "raw_payload_hash": self.raw_payload_hash,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
