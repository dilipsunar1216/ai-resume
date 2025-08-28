
import os
from datetime import timedelta

class Config:
    """Base configuration class."""

    # Application settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'

    # Database settings
    DATABASE_URL = 'sqlite:///resume_screening.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Resume parsing settings
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}

    # AI/ML settings
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    HUGGINGFACE_API_KEY = os.environ.get('HUGGINGFACE_API_KEY')

    # Bias detection thresholds
    BIAS_THRESHOLD = 0.05  # 5% demographic parity threshold
    FAIRNESS_THRESHOLD = 0.95  # 95% equalized odds threshold

    # Interview scheduling settings
    GOOGLE_CALENDAR_API_KEY = os.environ.get('GOOGLE_CALENDAR_API_KEY')
    OUTLOOK_API_KEY = os.environ.get('OUTLOOK_API_KEY')

    # Ranking settings
    SIMILARITY_THRESHOLD = 0.7
    MINIMUM_EXPERIENCE_WEIGHT = 0.3
    SKILLS_WEIGHT = 0.4
    EDUCATION_WEIGHT = 0.2
    CULTURAL_FIT_WEIGHT = 0.1

    # Cache settings
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379'

    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'app.log'

class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    DATABASE_URL = 'sqlite:///resume_screening_dev.db'

class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///resume_screening.db'

class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    DATABASE_URL = 'sqlite:///test.db'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
