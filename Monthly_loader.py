from monthly_loader_module import load_monthly_complaints

if __name__ == "__main__":
    result = load_monthly_complaints(
        csv_path="KJSL_complaints_2025_11.csv",
        db_path="complaints.duckdb",
    )
    print("Loader Summary:", result)
