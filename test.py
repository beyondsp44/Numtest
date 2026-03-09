import traceback
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
try:
    create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_ANON_KEY"))
    print("Success")
except Exception as e:
    traceback.print_exc()
