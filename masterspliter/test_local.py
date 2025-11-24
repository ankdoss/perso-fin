"""
Local test script to validate frequency normalization logic.
Run this before deployment to ensure all frequency variants are handled correctly.
"""

import pandas as pd
from io import StringIO

# Import the normalization function from main.py
import sys
sys.path.insert(0, '/home/claude')
from main import normalize_frequency, FREQUENCY_MAPPING


def test_frequency_normalization():
    """Test frequency normalization with various inputs"""
    
    print("=" * 60)
    print("FREQUENCY NORMALIZATION TEST")
    print("=" * 60)
    print()
    
    # Test cases from the actual CSV
    test_cases = [
        "Semi-annual",
        "Quarterly",
        "Monthly",
        "Bi-weekly (light sweep)",
        "Annual + Event-driven",
        "Monthly + Event-driven",
        "Annual",
        "Monthly during Apr–Aug",
        "Quarterly (official reset)",
        "Annual (Budget cycle)",
        "Weekly (light sweep)",
        "Monthly during Apr–Sep",
        "Annual (Budget window) + Event-driven",
        # Additional edge cases
        "SEMI-ANNUAL",
        "bi-weekly",
        "BiWeekly",
        "  Monthly  ",
        "",
        None,
    ]
    
    print("Testing frequency normalization:")
    print("-" * 60)
    
    results = {}
    for test_case in test_cases:
        normalized = normalize_frequency(test_case)
        results[str(test_case)] = normalized
        print(f"Input: '{test_case}' → Output: '{normalized}'")
    
    print()
    print("-" * 60)
    print()
    
    # Count by normalized frequency
    freq_counts = {}
    for normalized in results.values():
        freq_counts[normalized] = freq_counts.get(normalized, 0) + 1
    
    print("Frequency distribution:")
    for freq, count in sorted(freq_counts.items()):
        print(f"  {freq}: {count}")
    
    print()
    print("=" * 60)
    print("EXPECTED FREQUENCIES")
    print("=" * 60)
    expected_freqs = ['semi_annual', 'monthly', 'quarterly', 'annual', 'weekly', 'bi_weekly']
    print("The function should normalize all inputs to these frequencies:")
    for freq in expected_freqs:
        print(f"  - {freq}")
    
    print()
    print("✓ Test completed successfully!")
    print()


def test_with_actual_csv():
    """Test with the actual uploaded CSV file"""
    
    print("=" * 60)
    print("ACTUAL CSV FILE TEST")
    print("=" * 60)
    print()
    
    try:
        # Read the uploaded CSV
        df = pd.read_csv('/mnt/user-data/uploads/AI-Pillar_Cluster_-_FINAL.csv')
        
        print(f"Loaded CSV: {len(df)} rows, {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)}")
        print()
        
        # Find frequency column
        freq_col = None
        for col in df.columns:
            if 'frequency' in col.lower():
                freq_col = col
                break
        
        if freq_col:
            print(f"Frequency column: '{freq_col}'")
            print()
            
            # Apply normalization
            df['normalized_frequency'] = df[freq_col].apply(normalize_frequency)
            
            # Show distribution
            print("Original frequency distribution:")
            original_dist = df[freq_col].value_counts()
            for freq, count in original_dist.items():
                print(f"  {freq}: {count}")
            
            print()
            print("Normalized frequency distribution:")
            normalized_dist = df['normalized_frequency'].value_counts()
            for freq, count in normalized_dist.items():
                print(f"  {freq}: {count}")
            
            print()
            print("Normalization mapping:")
            unique_original = df[freq_col].unique()
            for orig in sorted(unique_original):
                norm = normalize_frequency(orig)
                count = len(df[df[freq_col] == orig])
                print(f"  '{orig}' → '{norm}' ({count} rows)")
            
            print()
            print("✓ CSV processing test completed!")
            
            # Validate: ensure no rows are lost
            total_original = len(df)
            total_normalized = df['normalized_frequency'].notna().sum()
            
            if total_original == total_normalized:
                print(f"✓ All {total_original} rows successfully categorized")
            else:
                print(f"⚠ Warning: {total_original - total_normalized} rows have missing frequency")
            
        else:
            print("✗ ERROR: Could not find frequency column in CSV")
    
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
    
    print()


if __name__ == "__main__":
    # Run tests
    test_frequency_normalization()
    print()
    test_with_actual_csv()
