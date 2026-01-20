# Real Estate Comp Inventory Tracker

A custom web application that scrapes real estate data from Zillow or Redfin, calculates comparable sale prices over a trailing period, and identifies current inventory within your specified price tolerance.

## Features

- **Web Scraping**: Automatically scrapes property data from Zillow or Redfin
- **Flexible Time Periods**: Use 1-year, 6-month, or custom trailing comps
- **Adjustable Tolerance**: Filter inventory by 10%, 5%, or any custom percentage
- **Advanced Filters**: Filter by bedrooms, bathrooms, and square footage
- **Beautiful Dashboard**: Clean, responsive web interface with real-time analysis
- **Comp Analysis**: See median comp prices and recent comparable sales
- **Inventory Tracking**: View current inventory within your price range

## Requirements

- Python 3.8 or higher
- Chrome browser (for web scraping)
- Internet connection

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Verify Chrome is installed** (required for Selenium)
   - The scraper will automatically download the appropriate ChromeDriver

## Usage

### Starting the Application

1. **Run the Flask application**:
```bash
python app.py
```

2. **Open your browser** and navigate to:
```
http://localhost:5000
```

### Using the Dashboard

1. **Enter Search Parameters**:
   - **Zip Code**: The area you want to analyze (required)
   - **Data Source**: Choose Zillow or Redfin
   - **Comp Time Period**: How many months back to look for comps (default: 12 months)
   - **Price Tolerance**: Percentage range for filtering inventory (default: 10%)

2. **Optional Filters** (refine your search):
   - **Bedrooms**: Only include properties with specific bedroom count
   - **Bathrooms**: Only include properties with specific bathroom count
   - **Square Footage**: Set min/max square footage range

3. **Click "Analyze Market"**:
   - The app will scrape recent sales and current inventory
   - This takes 30-60 seconds (be patient!)
   - Results will display when complete

### Understanding the Results

**Market Analysis Summary**:
- **Comp Price**: Median price of comparable sales
- **Price Range**: Min/max prices based on your tolerance
- **Comps Found**: Number of comparable sales found
- **Matching Inventory**: Current listings within your price range

**Recent Comparable Sales**:
- Table showing recently sold properties used for comp calculation
- Includes price, beds, baths, sqft, and sold date

**Current Inventory in Range**:
- Active listings within your price tolerance
- Shows % difference vs. comp price (green = below comp, red = above comp)

## Configuration Examples

### Example 1: Conservative 6-Month Analysis
- **Time Period**: 6 months
- **Price Tolerance**: 5%
- Use this for fast-moving markets where recent comps are most relevant

### Example 2: Broad 1-Year Analysis
- **Time Period**: 12 months
- **Price Tolerance**: 10%
- Use this for stable markets or when you need more comp data

### Example 3: Specific Property Type
- **Time Period**: 12 months
- **Price Tolerance**: 10%
- **Beds**: 3
- **Baths**: 2
- **Sqft**: 1500-2000
- Use this to find very specific comparable properties

## How It Works

1. **Web Scraping**:
   - Uses Selenium to scrape Zillow/Redfin
   - Collects sold properties (comps) and current listings (inventory)
   - Extracts price, address, beds, baths, sqft, sold date

2. **Comp Calculation**:
   - Filters sold properties by date (trailing 1 year, 6 months, etc.)
   - Applies optional filters (beds, baths, sqft)
   - Calculates median comp price

3. **Inventory Filtering**:
   - Takes current active listings
   - Filters by comp price ± tolerance percentage
   - Shows only inventory within your target range

4. **Display Results**:
   - Interactive dashboard with summary stats
   - Sortable tables of comps and inventory
   - Visual indicators for price differences

## Limitations & Notes

- **Scraping Limitations**: Web scraping can be blocked or rate-limited by Zillow/Redfin
- **Data Accuracy**: Scraped data may not be 100% complete or accurate
- **Performance**: Scraping takes time; expect 30-60 seconds per search
- **Legal**: Use responsibly and respect website terms of service
- **Prototype**: This is a working prototype; production use would require API access

## Future Enhancements

- **Machine Learning**: Auto-learn comp criteria per submarket
- **Geographic Filtering**: Use actual distance/radius instead of just zip code
- **Multiple Markets**: Compare different zip codes side-by-side
- **Historical Tracking**: Save searches and track changes over time
- **Email Alerts**: Get notified when new inventory matches your criteria
- **API Integration**: Direct API access (requires paid API keys)
- **Export Options**: Download results as CSV/Excel

## Troubleshooting

### "Chrome not found" error
- Install Google Chrome browser
- Or update the scraper.py to use a different browser

### "No properties found" error
- Try a different zip code
- Check if Zillow/Redfin has data for that area
- Try switching data sources (Zillow ↔ Redfin)

### Slow performance
- This is normal; web scraping takes time
- Consider using API integration for faster results

### "Scraping blocked" error
- Websites may block automated scraping
- Try again later or use a different data source
- For production use, get official API access

## Technology Stack

- **Backend**: Python Flask
- **Web Scraping**: Selenium + BeautifulSoup
- **Frontend**: HTML, CSS, JavaScript
- **Data Processing**: Pandas, Python statistics

## License

This is a prototype project for educational purposes. Use responsibly.

## Support

For issues or questions, please refer to the code comments or modify as needed.
