from app.scripts.load_reference_json_to_chroma import load_reference_json


def main() -> None:
    inserted_count = load_reference_json(force=True)
    print(f"Seeded {inserted_count} reference documents into the Chroma collection file.")


if __name__ == "__main__":
    main()
