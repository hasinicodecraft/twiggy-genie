
from backend.database import Base, engine
from backend import models

def create_tables():
    try:
        Base.metadata.create_all(bind=engine)
        print("SUCCESS: Database tables created!")
        print("Tables:")

        for table_name in Base.metadata.tables:
            print("-", table_name)

    except Exception as error:
        print("DATABASE TABLE CREATION FAILED")
        print(error)

if __name__ == "__main__":
    create_tables()
