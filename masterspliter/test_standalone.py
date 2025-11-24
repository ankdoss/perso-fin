"""
Standalone test script for frequency normalization (no GCP dependencies needed).
"""

import pandas as pd
import re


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


def test_frequency_normalization():
    """Test frequency normalization with various inputs"""
    
    print("=" * 70)
    print("FREQUENCY NORMALIZATION TEST")
    print("=" * 70)
    print()
    
    # Test cases from the actual CSV
    test_cases = [
        ("Semi-annual", "semi_annual"),
        ("Quarterly", "quarterly"),
        ("Monthly", "monthly"),
        ("Bi-weekly (light sweep)", "bi_weekly"),
        ("Annual + Event-driven", "annual"),
        ("Monthly + Event-driven", "monthly"),
        ("Annual", "annual"),
        ("Monthly during Apr–Aug", "monthly"),
        ("Quarterly (official reset)", "quarterly"),
        ("Annual (Budget cycle)", "annual"),
        ("Weekly (light sweep)", "weekly"),
        ("Monthly during Apr–Sep", "monthly"),
        ("Annual (Budget window) + Event-driven", "annual"),
        ("SEMI-ANNUAL", "semi_annual"),
        ("bi-weekly", "bi_weekly"),
        ("BiWeekly", "bi_weekly"),
        ("  Monthly  ", "monthly"),
    ]
    
    print("Testing frequency normalization:")
    print("-" * 70)
    
    all_passed = True
    for input_val, expected in test_cases:
        result = normalize_frequency(input_val)
        status = "✓" if result == expected else "✗"
        if result != expected:
            all_passed = False
        print(f"{status} Input: '{input_val}' → Output: '{result}' (Expected: '{expected}')")
    
    print()
    print("-" * 70)
    
    if all_passed:
        print("✓ All tests PASSED!")
    else:
        print("✗ Some tests FAILED!")
    
    print()


def test_with_actual_csv():
    """Test with the actual uploaded CSV file"""
    
    print("=" * 70)
    print("ACTUAL CSV FILE TEST")
    print("=" * 70)
    print()
    
    try:
        # Read the uploaded CSV
        df = pd.read_csv('/mnt/user-data/uploads/AI-Pillar_Cluster_-_FINAL.csv')
        
        print(f"✓ Loaded CSV: {len(df)} rows, {len(df.columns)} columns")
        print(f"  Columns: {list(df.columns)}")
        print()
        
        # Find frequency column
        freq_col = None
        for col in df.columns:
            if 'frequency' in col.lower():
                freq_col = col
                break
        
        if freq_col:
            print(f"✓ Found frequency column: '{freq_col}'")
            print()
            
            # Apply normalization
            df['normalized_frequency'] = df[freq_col].apply(normalize_frequency)
            
            # Show distribution
            print("Original frequency values:")
            print("-" * 70)
            original_dist = df[freq_col].value_counts().sort_index()
            for freq, count in original_dist.items():
                normalized = normalize_frequency(freq)
                print(f"  '{freq}' → '{normalized}' | {count} rows")
            
            print()
            print("Normalized frequency distribution:")
            print("-" * 70)
            normalized_dist = df['normalized_frequency'].value_counts().sort_index()
            total = 0
            for freq, count in normalized_dist.items():
                print(f"  {freq}: {count} rows")
                total += count
            
            print()
            print(f"Total rows: {total}")
            
            # Validate: ensure no rows are lost
            total_original = len(df)
            total_normalized = df['normalized_frequency'].notna().sum()
            
            print()
            if total_original == total_normalized:
                print(f"✓ SUCCESS: All {total_original} rows successfully categorized")
            else:
                print(f"✗ WARNING: {total_original - total_normalized} rows have missing frequency")
            
            print()
            print("Files that would be created:")
            print("-" * 70)
            for freq in sorted(normalized_dist.index):
                count = normalized_dist[freq]
                print(f"  gs://global-scraper/personal_finance/INS/{freq}/{{epoch}}/data.csv")
                print(f"    └─ {count} rows")
            
        else:
            print("✗ ERROR: Could not find frequency column in CSV")
    
    except FileNotFoundError:
        print("✗ ERROR: CSV file not found at /mnt/user-data/uploads/AI-Pillar_Cluster_-_FINAL.csv")
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print()


if __name__ == "__main__":
    # Run tests
    test_frequency_normalization()
    print()
    test_with_actual_csv()
    
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print()
    print("Next steps:")
    print("  1. Review the test results above")
    print("  2. If all tests pass, deploy using: ./deploy.sh")
    print("  3. Upload a test file to: gs://global-scraper/personal_finance/MASTER/{epoch}/master.csv")
    print("  4. Monitor logs: gcloud functions logs read process-master-csv --gen2")
    print()
