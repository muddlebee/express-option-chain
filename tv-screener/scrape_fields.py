"""
Scrape all TradingView Screener fields from the documentation page
and save them to a JSON file.
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from pathlib import Path

def parse_field_names(name_text):
    """
    Parse field names that may contain multiple variants with timeframes.
    Handles cases where field names are concatenated without spaces.
    Example: "changechangechange|1change|5" -> ["change", "change|1", "change|5"]
    """
    # First, try splitting by whitespace
    if ' ' in name_text:
        parts = name_text.split()
    else:
        # Handle concatenated field names like "changechangechange|1change|5change|15..."
        # Strategy: Find the base field name, then extract all |timeframe variants
        
        # Pattern to find all |timeframe occurrences
        timeframe_pattern = r'\|([0-9]+[WM]?)'
        timeframes = re.findall(timeframe_pattern, name_text)
        
        if timeframes:
            # Find the base field name (everything before the first |)
            first_pipe = name_text.find('|')
            if first_pipe > 0:
                before_pipe = name_text[:first_pipe]
                
                # The base name might be repeated (e.g., "changechangechange")
                # Find the shortest repeating unit
                base = before_pipe
                for i in range(1, len(before_pipe) // 2 + 1):
                    pattern = before_pipe[:i]
                    repeats = len(before_pipe) // len(pattern)
                    if before_pipe == pattern * repeats:
                        base = pattern
                        break
                
                # Build list: base + base|timeframe for each timeframe
                parts = [base]
                for tf in timeframes:
                    parts.append(f"{base}|{tf}")
            else:
                # No | found, single field name
                parts = [name_text]
        else:
            # No timeframes found, might be a single field name or repeated pattern
            # Check if it's a repeated pattern
            text = name_text
            base = text
            for i in range(1, len(text) // 2 + 1):
                pattern = text[:i]
                repeats = len(text) // len(pattern)
                if text == pattern * repeats:
                    base = pattern
                    break
            parts = [base]
    
    # Remove duplicates while preserving order
    seen = set()
    unique_parts = []
    for part in parts:
        if part and part not in seen:
            seen.add(part)
            unique_parts.append(part)
    
    return unique_parts if unique_parts else [name_text]

def scrape_tradingview_fields():
    """Scrape all fields from the TradingView Screener fields page."""
    url = "https://shner-elmo.github.io/TradingView-Screener/fields/stocks.html"
    
    print(f"Fetching data from {url}...")
    response = requests.get(url)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Find the table
    table = soup.find('table')
    if not table:
        raise ValueError("Table not found on the page")
    
    # Extract all rows from tbody
    tbody = table.find('tbody')
    if not tbody:
        # If no tbody, try to find rows directly in table
        rows = table.find_all('tr')[1:]  # Skip header row
    else:
        rows = tbody.find_all('tr')
    
    fields = []
    seen_fields = set()  # Track unique field names to avoid duplicates
    
    for row in rows:
        cells = row.find_all(['td', 'th'])
        if len(cells) >= 3:
            name_text = cells[0].get_text(strip=True)
            display_name = cells[1].get_text(strip=True)
            field_type = cells[2].get_text(strip=True)
            
            # Skip header rows
            if name_text.lower() in ['name', 'display name', 'type']:
                continue
            
            # Only process if we have valid data
            if name_text and display_name and field_type:
                # Parse field names (may contain multiple variants)
                field_names = parse_field_names(name_text)
                
                for field_name in field_names:
                    # Create unique key to avoid duplicates
                    field_key = (field_name, field_type)
                    
                    if field_key not in seen_fields:
                        seen_fields.add(field_key)
                        fields.append({
                            'name': field_name,
                            'display_name': display_name,
                            'type': field_type
                        })
    
    return fields

def main():
    """Main function to scrape and save fields."""
    try:
        fields = scrape_tradingview_fields()
        
        # Save to JSON file
        output_file = Path(__file__).parent / 'tradingview_fields.json'
        
        output_data = {
            'total_fields': len(fields),
            'fields': fields
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nSuccessfully scraped {len(fields)} fields")
        print(f"Saved to {output_file}")
        
        # Print first few fields as sample
        print("\nSample fields:")
        for field in fields[:5]:
            print(f"  - {field['name']}: {field['display_name']} ({field['type']})")
        
        return fields
        
    except Exception as e:
        print(f"Error: {e}")
        raise

if __name__ == "__main__":
    main()
