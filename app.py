from flask import Flask
import os

from models.database import create_tables

from routes.main import main
from routes.auth import auth
from routes.admin import admin

app = Flask(__name__)

# =====================================
# Secret Key
# =====================================

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "antidrugclub_secret_key"
)

# =====================================
# Upload Folders
# =====================================

GALLERY_UPLOAD_FOLDER = os.path.join("static", "uploads", "gallery")
EVENT_UPLOAD_FOLDER = os.path.join("static", "uploads", "events")
PROFILE_UPLOAD_FOLDER = os.path.join("static", "uploads", "profiles")

app.config["GALLERY_UPLOAD_FOLDER"] = GALLERY_UPLOAD_FOLDER
app.config["EVENT_UPLOAD_FOLDER"] = EVENT_UPLOAD_FOLDER
app.config["PROFILE_UPLOAD_FOLDER"] = PROFILE_UPLOAD_FOLDER

# Create upload folders

os.makedirs(GALLERY_UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EVENT_UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROFILE_UPLOAD_FOLDER, exist_ok=True)

# =====================================
# Create Database
# =====================================

create_tables()

# =====================================
# Register Blueprints
# =====================================

app.register_blueprint(main)
app.register_blueprint(auth)
app.register_blueprint(admin)

# =====================================
# Run Server
# =====================================

if __name__ == "__main__":

    app.run(debug=True)