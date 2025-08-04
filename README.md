# Google Maps Bar Scraper

An automated web scraping tool built with Python and Playwright to extract comprehensive bar information from Google Maps.

## Features

- 🔍 **Search Automation**: Automatically searches for bars in Vietnam
- 📊 **Data Extraction**: Extracts detailed information including:
  - Bar name and ratings
  - Review counts
  - Addresses and phone numbers
  - Operating hours (with expansion handling)
  - Menu image URLs
- 🛡️ **Robust Error Handling**: Language-agnostic selectors and comprehensive error management
- ⚡ **Performance Optimized**: Optimized timeouts and efficient data processing
- 📁 **Structured Output**: Saves data to timestamped JSON files

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd GoogleMap
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Install Playwright browsers**
   ```bash
   playwright install
   ```

## Usage

Run the scraper:
```bash
python google_maps_scraper.py
```

The script will:
1. Search for "bars in Vietnam" on Google Maps
2. Extract basic information from search results
3. Click into each bar's detail page
4. Extract comprehensive information including hours and menu images
5. Save results to `output/bars in Vietnam_YYYYMMDD.json`

## Configuration

Edit `google_maps_scraper.py` to modify:
- `search_query`: Change search term
- `max_results`: Set number of bars to scrape (None for all)
- `output_dir`: Change output directory

## Output Format

```json
{
  "BarName": "Bar Name",
  "BarRating": "4.5",
  "BarReviewCount": "123",
  "BarDetailUrl": "https://...",
  "BarAddress": "123 Street, City",
  "BarPhone": "+84 123 456 789",
  "Hours": {
    "Monday": "9 AM–1 AM",
    "Tuesday": "9 AM–1 AM",
    // ... other days
  },
  "BarMenuPhotoUrls": [
    "https://...",
    "https://..."
  ]
}
```

## Technical Details

- **Framework**: Playwright for browser automation
- **Language**: Python 3.8+
- **Architecture**: Modular class-based design
- **Error Handling**: Comprehensive try-catch blocks
- **Selectors**: Language-agnostic XPath and CSS selectors

## Requirements

- Python 3.8+
- Playwright
- Virtual environment (recommended)

## License

This project is for educational purposes. Please respect Google Maps' terms of service and rate limiting policies.

## Contributing

Feel free to submit issues and enhancement requests! 