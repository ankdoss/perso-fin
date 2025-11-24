"""
Google Cloud Function to process master.csv files and segregate by frequency.

Triggered when a file is uploaded to:
gs://global_scraper/personal_finance/MASTER/{epoch}/master.csv

Processes and outputs to:
gs://global_scraper/personal_finance/INS/{frequency}/{epoch}/data.csv
"""

import os
import re
import pandas as pd
from google.cloud import storage
from datetime import datetime
import functions_framework

# Frequency normalization mapping
FREQUENCY_MAPPING = {
    # Direct mappings
    'semi-annual': 'semi_annual',
    'semi_annual': 'semi_annual',
    'monthly': 'monthly',
    'quarterly': 'quarterly',
    'annual': 'annual',
    'weekly': 'weekly',
    'bi-weekly': 'bi_weekly',
    'bi_weekly': 'bi_weekly',
    'biweekly': 'bi_weekly',

    # Compound frequencies - extract primary frequency
    'annual + event-driven': 'annual',
    'monthly + event-driven': 'monthly',
    'quarterly (official reset)': 'quarterly',
    'annual (budget cycle)': 'annual',
    'annual (budget window) + event-driven': 'annual',
    'bi-weekly (light sweep)': 'bi_weekly',
    'weekly (light sweep)': 'weekly',

    # Seasonal monthly - treat as monthly
    'monthly during apr–aug': 'monthly',
    'monthly during apr-aug': 'monthly',
    'monthly during apr–sep': 'monthly',
    'monthly during apr-sep': 'monthly',
}


def normalize_frequency(frequency_value):
    """
    Normalize frequency value to standard format.
    
    Args:
        frequency_value: Raw frequency string from CSV
        
    Returns:
        Normalized frequency string (semi_annual, monthly, quarterly, etc.)
    """
    if pd.isna(frequency_value) or not frequency_value:
        return 'unknown'

    # Convert to lowercase and strip whitespace
    freq_lower = str(frequency_value).lower().strip()

    # Direct mapping lookup
    if freq_lower in FREQUENCY_MAPPING:
        return FREQUENCY_MAPPING[freq_lower]

    # Pattern matching for variations
    if 'semi-annual' in freq_lower or 'semi annual' in freq_lower:
        return 'semi_annual'
    elif 'bi-weekly' in freq_lower or 'bi weekly' in freq_lower or 'biweekly' in freq_lower:
        return 'bi_weekly'
    elif 'quarterly' in freq_lower:
        return 'quarterly'
    elif 'monthly' in freq_lower:
        return 'monthly'
    elif 'annual' in freq_lower:
        return 'annual'
    elif 'weekly' in freq_lower:
        return 'weekly'

    # If no match found, return as-is with underscore
    return freq_lower.replace('-', '_').replace(' ', '_')


def extract_epoch_from_path(blob_name):
    """
    Extract epoch timestamp from blob path.
    
    Expected path: personal_finance/MASTER/{epoch}/master.csv
    
    Args:
        blob_name: Full blob path
        
    Returns:
        Epoch timestamp string or None
    """
    # Pattern: personal_finance/MASTER/{epoch}/master.csv
    pattern = r'personal_finance/MASTER/(\d+)/.*\.csv'
    match = re.search(pattern, blob_name)

    if match:
        return match.group(1)

    return None


def process_master_csv(bucket_name, blob_name):
    """
    Process master.csv file and segregate by frequency.
    
    Args:
        bucket_name: GCS bucket name
        blob_name: Full path to the CSV blob
    """
    print(f"Processing file: gs://{bucket_name}/{blob_name}")

    # Initialize storage client
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)

    # Extract epoch timestamp
    epoch = extract_epoch_from_path(blob_name)
    if not epoch:
        print(f"ERROR: Could not extract epoch from path: {blob_name}")
        return

    print(f"Extracted epoch: {epoch}")

    # Download the CSV file
    blob = bucket.blob(blob_name)
    csv_content = blob.download_as_text()

    # Read CSV into pandas DataFrame
    from io import StringIO
    df = pd.read_csv(StringIO(csv_content))

    print(f"Loaded CSV with {len(df)} rows and columns: {list(df.columns)}")

    # Identify the frequency column (case-insensitive search)
    frequency_column = None
    for col in df.columns:
        if 'frequency' in col.lower():
            frequency_column = col
            break

    if frequency_column is None:
        print("ERROR: Could not find frequency column in CSV")
        return

    print(f"Using frequency column: {frequency_column}")

    # Normalize frequency values
    df['normalized_frequency'] = df[frequency_column].apply(normalize_frequency)

    # Get unique frequencies
    unique_frequencies = df['normalized_frequency'].unique()
    print(f"Found frequencies: {sorted(unique_frequencies)}")

    # Segregate and upload by frequency
    for frequency in unique_frequencies:
        # Filter rows for this frequency
        freq_df = df[df['normalized_frequency'] == frequency].copy()

        # Remove the helper column before saving
        freq_df = freq_df.drop(columns=['normalized_frequency'])

        # Define output path: personal_finance/INS/{frequency}/{epoch}/data.csv
        output_path = f"personal_finance/INS/{frequency}/{epoch}/data.csv"

        # Convert DataFrame to CSV string
        csv_string = freq_df.to_csv(index=False)

        # Upload to GCS
        output_blob = bucket.blob(output_path)
        output_blob.upload_from_string(csv_string, content_type='text/csv')

        print(f"✓ Uploaded {len(freq_df)} rows to gs://{bucket_name}/{output_path}")

    print(f"Processing complete! Segregated data into {len(unique_frequencies)} frequency categories.")


@functions_framework.cloud_event
def process_master_file(cloud_event):
    """
    Cloud Function entry point triggered by Cloud Storage.
    
    Args:
        cloud_event: CloudEvent object with GCS event data
    """
    # Extract event data
    data = cloud_event.data

    bucket_name = data["bucket"]
    blob_name = data["name"]

    print(f"Event triggered for: gs://{bucket_name}/{blob_name}")

    # Check if this is a MASTER folder upload
    if 'personal_finance/MASTER/' not in blob_name:
        print(f"Ignoring file - not in MASTER folder: {blob_name}")
        return

    # Check if it's a CSV file
    if not blob_name.lower().endswith('.csv'):
        print(f"Ignoring file - not a CSV: {blob_name}")
        return

    # Process the file
    try:
        process_master_csv(bucket_name, blob_name)
        print("SUCCESS: File processed successfully")
    except Exception as e:
        print(f"ERROR: Failed to process file: {str(e)}")
        raise


# For local testing
if __name__ == "__main__":
    # Test with sample data
    print("Local testing mode - not recommended for production")
    print("Deploy to GCP and test with actual file uploads")
