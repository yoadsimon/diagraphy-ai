"""
Extract Module - API Data Extraction

This module handles fetching data from external API sources.
"""

import json


def extract_from_api():
    """
    Extract data from API source.
    
    Main entry point for the extraction phase. Coordinates fetching
    data from the API and parsing the response.
    
    Returns:
        list: List of raw data records from API
    """
    print("  Connecting to API...")
    
    # Fetch raw data from API
    api_response = fetch_api_data()
    
    if not api_response:
        print("  Error: Failed to fetch data from API")
        return None
    
    # Parse the JSON response
    parsed_data = parse_json_response(api_response)
    
    print(f"  Successfully extracted {len(parsed_data)} records")
    return parsed_data


def fetch_api_data():
    """
    Fetch raw data from API endpoint.
    
    Makes HTTP request to external API and retrieves raw response.
    In a real implementation, this would use requests library.
    
    Returns:
        str: Raw API response (JSON string)
    """
    # Mock API response for demonstration
    mock_response = json.dumps([
        {"id": 1, "name": "Alice", "email": "alice@example.com", "age": 30},
        {"id": 2, "name": "Bob", "email": "bob@example.com", "age": None},
        {"id": 3, "name": "Charlie", "email": "charlie@example.com", "age": 25},
        {"id": 4, "name": None, "email": "dave@example.com", "age": 35},
    ])
    
    return mock_response


def parse_json_response(response):
    """
    Parse JSON response from API.
    
    Converts raw JSON string into Python data structures.
    
    Args:
        response (str): Raw JSON response string
        
    Returns:
        list: Parsed data as Python list of dictionaries
    """
    try:
        data = json.loads(response)
        return data
    except json.JSONDecodeError as e:
        print(f"  Error parsing JSON: {e}")
        return []
