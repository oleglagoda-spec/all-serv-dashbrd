from app.crud import create_demo_user_if_not_exists
from app.database import SessionLocal


def run_seed():
    db = SessionLocal()
    try:
        create_demo_user_if_not_exists(db)
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
