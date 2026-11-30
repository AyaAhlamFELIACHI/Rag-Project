import os
from dotenv import load_dotenv

load_dotenv()
DATASET_NAME = os.getenv("DATASET_NAME", "antoinejeannot/jurisprudence")
DATASET_SPLIT = os.getenv("DATASET_SPLIT", "train")
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "5"))
TOP_K = int(os.getenv("TOP_K", "5"))
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
DATA_DIR = os.getenv("DATA_DIR", "data")
