"""
Transform Module - Data Cleaning and Validation

This module handles data transformation, validation, and cleaning operations.
"""


def transform_data(raw_data):
    """
    Transform and clean raw data.
    
    Main entry point for the transformation phase. Coordinates validation
    and cleaning of extracted data.
    
    Args:
        raw_data (list): Raw data from extraction phase
        
    Returns:
        list: Cleaned and validated data records
    """
    print("  Validating data quality...")
    
    # Validate the data
    if not validate_data(raw_data):
        print("  Error: Data validation failed")
        return None
    
    # Clean the data
    cleaned_data = clean_data(raw_data)
    
    print(f"  Successfully transformed {len(cleaned_data)} records")
    return cleaned_data


def validate_data(data):
    """
    Validate data quality and structure.
    
    Checks that data meets basic quality requirements:
    - Data is not empty
    - Data is a list
    - Each record is a dictionary
    
    Args:
        data (list): Data to validate
        
    Returns:
        bool: True if data is valid, False otherwise
    """
    if not data:
        print("  Validation error: Data is empty")
        return False
    
    if not isinstance(data, list):
        print("  Validation error: Data is not a list")
        return False
    
    for record in data:
        if not isinstance(record, dict):
            print("  Validation error: Record is not a dictionary")
            return False
    
    print("  Data validation passed")
    return True


def clean_data(data):
    """
    Clean and standardize data.
    
    Performs cleaning operations:
    - Removes records with null names
    - Fills missing age values with default
    - Standardizes email formats
    
    Args:
        data (list): Data to clean
        
    Returns:
        list: Cleaned data records
    """
    cleaned_records = []
    
    for record in data:
        # Skip records with missing name
        if not record.get("name"):
            print(f"  Skipping record with missing name: {record.get('id')}")
            continue
        
        # Fill missing age with default value
        if record.get("age") is None:
            record["age"] = 0
        
        # Standardize email to lowercase
        if record.get("email"):
            record["email"] = record["email"].lower()
        
        cleaned_records.append(record)
    
    return cleaned_records
