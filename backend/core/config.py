import os
from dotenv import load_dotenv

# Load environment file
load_dotenv()

# Environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
IMAGEKIT_PRIVATE_KEY = os.getenv("IMAGEKIT_PRIVATE_KEY", "")
IMAGEKIT_PUBLIC_KEY = os.getenv("IMAGEKIT_PUBLIC_KEY", "")
IMAGEKIT_ENDPOINT = os.getenv("IMAGEKIT_ENDPOINT", "")

# Database url
DATABASE_URL = "sqlite:///./thumbnailforge.db"
