from flask import Flask
from backend.models import db

from dotenv import load_dotenv
import os

# Declare app globally
app = Flask(__name__)

def setup_app():
    # Load environment variables from .env file
    load_dotenv()

    # Set the configuration for SQLAlchemy and secret key from environment variables
    db_uri = os.getenv('SQLALCHEMY_DATABASE_URI')
    if not db_uri and os.getenv('VERCEL'):
        # Serverless filesystem is read-only except /tmp: copy the demo database there.
        # Data written on the live demo is temporary and resets when the instance restarts.
        import shutil
        src = os.path.join(app.instance_path, 'demo_database.sqlite3')
        dst = '/tmp/quizmaster_demo.sqlite3'
        if not os.path.exists(dst):
            shutil.copy(src, dst)
        db_uri = f'sqlite:///{dst}'
    app.config['SQLALCHEMY_DATABASE_URI'] = db_uri or 'sqlite:///demo_database.sqlite3'
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY') or os.urandom(32).hex()
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Disable modification tracking

    # Initialize the SQLAlchemy object with the app
    db.init_app(app)

    # Direct access to other models
    app.app_context().push()

    # Debug mode only when explicitly requested (never on the public deployment)
    app.debug = os.getenv('FLASK_DEBUG') == '1'
    print("Quiz Application starting...  Under process!!!")

# Calling setup function
setup_app()

# Import controllers (routes) after app setup to avoid circular imports
from backend.controllers import *

if __name__ == '__main__':
    # Run the application
    app.run(debug=True)