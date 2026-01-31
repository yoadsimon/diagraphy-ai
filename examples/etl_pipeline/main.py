"""
Main ETL Pipeline Orchestrator

This module orchestrates the complete ETL (Extract, Transform, Load) process.
"""

from extract import extract_from_api
from transform import transform_data
from load import load_to_sqlite


def main():
    """
    Main ETL pipeline orchestrator.
    
    Executes the three-phase ETL process:
    1. Extract data from API
    2. Transform and clean the data
    3. Load data into SQLite database
    
    Returns:
        bool: True if pipeline completed successfully, False otherwise
    """
    print("Starting ETL Pipeline...")
    
    try:
        # Phase 1: Extract
        print("Phase 1: Extracting data from API...")
        raw_data = extract_from_api()
        
        if not raw_data:
            print("Error: No data extracted")
            return False
        
        # Phase 2: Transform
        print("Phase 2: Transforming data...")
        cleaned_data = transform_data(raw_data)
        
        if not cleaned_data:
            print("Error: Data transformation failed")
            return False
        
        # Phase 3: Load
        print("Phase 3: Loading data to database...")
        success = load_to_sqlite(cleaned_data)
        
        if success:
            print("ETL Pipeline completed successfully!")
            return True
        else:
            print("Error: Failed to load data")
            return False
            
    except Exception as e:
        print(f"ETL Pipeline failed with error: {e}")
        return False


if __name__ == "__main__":
    main()
