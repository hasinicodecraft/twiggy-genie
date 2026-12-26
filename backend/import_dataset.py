
import json
from pathlib import Path

from sqlalchemy import text

from backend.database import Base, engine, SessionLocal
from backend.models import Restaurant, Dish


DATA_DIR = Path(__file__).resolve().parent.parent / "twiggy_genie_v1"


def load_json(filename):
    path = DATA_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def import_dataset():
    print("Reading dataset...")

    restaurants_data = load_json("restaurants.json")
    dishes_data = load_json("dishes.json")

    print("Restaurants found:", len(restaurants_data))
    print("Dishes found:", len(dishes_data))

    # Add new columns to the existing empty tables.
    with engine.begin() as connection:
        connection.execute(text(
            "ALTER TABLE restaurants "
            "ADD COLUMN IF NOT EXISTS open_hours VARCHAR(30)"
        ))
        connection.execute(text(
            "ALTER TABLE restaurants "
            "ADD COLUMN IF NOT EXISTS price_band INTEGER"
        ))
        connection.execute(text(
            "ALTER TABLE dishes "
            "ADD COLUMN IF NOT EXISTS veg_type VARCHAR(20) "
            "NOT NULL DEFAULT 'unknown'"
        ))

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        print("Importing restaurants...")

        for item in restaurants_data:
            restaurant = Restaurant(
                id=item["id"],
                name=item["name"],
                city=item["city"],
                cuisine=item.get("cuisine"),
                description=item.get("description"),
                latitude=item.get("lat"),
                longitude=item.get("lng"),
                rating=item.get("rating"),
                is_open=item.get("is_open", True),
                open_hours=item.get("open_hours"),
                price_band=item.get("price_band")
            )

            db.merge(restaurant)

        db.flush()
        print("Restaurants imported successfully.")

        print("Importing dishes...")

        for item in dishes_data:
            veg_type = str(item.get("veg_type", "unknown")).lower()

            dish = Dish(
                id=item["id"],
                restaurant_id=item["restaurant_id"],
                name=item["name"],
                price=int(item["price"]),
                veg_type=veg_type,
                is_veg=(veg_type == "veg"),
                contains_egg=(veg_type == "egg"),
                is_jain_friendly=item.get("jain_friendly"),
                spice_level=str(item.get("spice_level", "")),
                allergens=item.get("allergens") or [],
                prep_time_min=int(item.get("prep_minutes", 20)),
                rating=item.get("rating")
            )

            db.merge(dish)

        db.commit()

        print("\nIMPORT COMPLETED SUCCESSFULLY!")
        print("Restaurants imported:", len(restaurants_data))
        print("Dishes imported:", len(dishes_data))

    except Exception as error:
        db.rollback()
        print("\nIMPORT FAILED")
        print(error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_dataset()
