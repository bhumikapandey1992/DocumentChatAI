import os
from dotenv import load_dotenv

load_dotenv(dotenv_path='../.env')

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:////Users/bhumikapandey/Downloads/DocumentChatAI/backend/documentchat.db",
)
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "backend/uploaded_files")
