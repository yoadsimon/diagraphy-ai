# ETL Pipeline Example

## Overview

This is a sample ETL (Extract, Transform, Load) pipeline that demonstrates a three-phase data processing workflow.

## Architecture

The ETL pipeline consists of three main phases:

1. **Extract**: Fetch data from a REST API endpoint
2. **Transform**: Clean and validate the extracted data
3. **Load**: Store the processed data into a SQLite database

## Data Flow

```
API Source → Extract → Transform → Load → SQLite Database
```

## Main Components

### Extract Phase
- Fetches data from an external API
- Parses JSON response
- Handles connection errors

### Transform Phase
- Validates data quality
- Cleans null values and duplicates
- Standardizes data formats

### Load Phase
- Connects to SQLite database
- Creates tables if needed
- Inserts processed records

## Usage

```python
from main import main

# Run the complete ETL pipeline
main()
```

## Main Phases

1. **Data Extraction**: Retrieve raw data from source API
2. **Data Transformation**: Clean, validate, and standardize data
3. **Data Loading**: Persist data to destination database
