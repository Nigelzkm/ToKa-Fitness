from datetime import datetime
from ext_connection import db

class User(db.Model):

    __tablename__ = "Users"
    user_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), default="member", nullable=False)
    membership_type = db.Column(db.String(10), default="free", nullable=False)
    membership_status = db.Column(db.String(15), default="active", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Content(db.Model):
    __tablename__ = "content"

    content_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    category = db.Column(db.String(30), nullable=False)
    content_type = db.Column(db.String(10), nullable=False )
    access_level = db.Column(db.String(10), default="free", nullable=False)
    content_body = db.Column(db.Text, nullable=False)
    media_url = db.Column(db.String(500))
    published_by_user_id = db.Column(db.Integer, db.ForeignKey("Users.user_id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
