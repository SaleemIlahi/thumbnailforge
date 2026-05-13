import os
from dotenv import load_dotenv

# Load environment file
load_dotenv()

# Environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
IMAGEKIT_PRIVATE_KEY = os.getenv("IMAGEKIT_PRIVATE_KEY", "")
IMAGEKIT_PUBLIC_KEY = os.getenv("IMAGEKIT_PUBLIC_KEY", "")
IMAGEKIT_ENDPOINT = os.getenv("IMAGEKIT_ENDPOINT", "")
SUPERBASE_DATABASE_URL = os.getenv("SUPERBASE_DATABASE_URL", "")

# Database url
DATABASE_URL = SUPERBASE_DATABASE_URL
