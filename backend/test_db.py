
from backend.database import engine

try:
    with engine.connect() as connection:
        print("SUCCESS: Connected to PostgreSQL!")
        print("Database connection is working.")
except Exception as error:
    print("DATABASE CONNECTION FAILED")
    print(error)
