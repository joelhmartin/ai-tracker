from app import db
from sqlalchemy.sql import func

class Prompt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(1024), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self):
        return f'<Prompt "{self.text[:30]}...">'

class Brand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return f'<Brand {self.name}>'

class MentionLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(36), nullable=False, index=True)
    prompt_id = db.Column(db.Integer, db.ForeignKey('prompt.id'), nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey('brand.id'), nullable=False)
    timestamp = db.Column(db.DateTime(timezone=True), server_default=func.now())
    response_text = db.Column(db.Text, nullable=False)
    mentioned = db.Column(db.Boolean, nullable=False)

    prompt = db.relationship('Prompt', backref=db.backref('logs', lazy=True))
    brand = db.relationship('Brand', backref=db.backref('logs', lazy=True))