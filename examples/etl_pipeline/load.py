"""
Load Module - Database Loading

This module handles loading cleaned data into SQLite database.
"""


def load_to_sqlite(data):
    """
    Load data into SQLite database.
    
    Main entry point for the loading phase. Coordinates database
    connection and data insertion.
    
    Args:
        data (list): Cleaned data to load
        
    Returns:
        bool: True if load succeeded, False otherwise
    """
    print("  Connecting to database...")
    
    # Connect to database
    connection = connect_database()
    
    if not connection:
        print("  Error: Failed to connect to database")
        return False
    
    # Insert records into database
    success = insert_records(connection, data)
    
    if success:
        print(f"  Successfully loaded {len(data)} records to database")
        return True
    else:
        print("  Error: Failed to insert records")
        return False


def connect_database():
    """
    Establish connection to SQLite database.
    
    Creates or connects to SQLite database file.
    In a real implementation, this would use sqlite3 library.
    
    Returns:
        object: Database connection object (mock for demonstration)
    """
    # Mock database connection
    db_path = "etl_data.db"
    print(f"  Connected to database: {db_path}")
    
    # Return mock connection object
    return {"db_path": db_path, "connected": True}


def insert_records(connection, records):
    """
    Insert records into database table.
    
    Creates table if it doesn't exist and inserts all records.
    In a real implementation, this would execute SQL INSERT statements.
    
    Args:
        connection (object): Database connection
        records (list): Records to insert
        
    Returns:
        bool: True if insertion succeeded, False otherwise
    """
    if not connection or not connection.get("connected"):
        print("  Error: Invalid database connection")
        return False
    
    # Mock table creation and insertion
    print("  Creating table if not exists...")
    print("  Inserting records...")
    
    for record in records:
        # Mock SQL INSERT
        print(f"    Inserting: {record.get('name')} ({record.get('email')})")
    
    return True
