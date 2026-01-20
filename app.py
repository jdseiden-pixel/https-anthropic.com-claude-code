from flask import Flask, render_template, request, jsonify
from scraper import PropertyScraper
from comp_analyzer import CompAnalyzer
import json
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze market based on user input"""
    try:
        # Get form data
        data = request.get_json()

        zip_code = data.get('zip_code')
        source = data.get('source', 'zillow')  # zillow or redfin
        time_period = int(data.get('time_period', 12))  # months
        price_tolerance = float(data.get('price_tolerance', 10)) / 100  # convert % to decimal

        # Optional filters
        beds = data.get('beds')
        if beds:
            beds = int(beds)

        baths = data.get('baths')
        if baths:
            baths = float(baths)

        sqft_min = data.get('sqft_min')
        sqft_max = data.get('sqft_max')
        sqft_range = None
        if sqft_min and sqft_max:
            sqft_range = (int(sqft_min), int(sqft_max))

        # Initialize scraper and analyzer
        scraper = PropertyScraper()
        analyzer = CompAnalyzer(
            time_period_months=time_period,
            price_tolerance=price_tolerance
        )

        # Scrape data
        print(f"Scraping sold properties from {source} in {zip_code}...")
        sold_properties = scraper.get_property_data(zip_code, source=source, status='sold')

        print(f"Scraping current inventory from {source} in {zip_code}...")
        current_inventory = scraper.get_property_data(zip_code, source=source, status='for_sale')

        # Build config
        config = {
            'time_period_months': time_period,
            'price_tolerance': price_tolerance,
            'beds': beds,
            'baths': baths,
            'sqft_range': sqft_range,
        }

        # Analyze market
        analysis = analyzer.analyze_market(sold_properties, current_inventory, config)

        # Format response
        response = {
            'success': True,
            'comp_price': analysis['comp_price'],
            'comp_count': analysis['comp_count'],
            'total_inventory': analysis['total_inventory'],
            'filtered_inventory_count': analysis['filtered_inventory_count'],
            'price_range': analysis['price_range'],
            'config': analysis['config'],
            'stats': analysis['stats'],
            'summary': analyzer.get_summary(analysis),
            'comps': _format_properties(analysis['comps'][:20]),  # Limit to 20 for display
            'inventory': _format_properties(analysis['filtered_inventory'][:20]),
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def _format_properties(properties):
    """Format properties for JSON response"""
    formatted = []
    for prop in properties:
        formatted_prop = {
            'address': prop.get('address', 'N/A'),
            'price': prop.get('price'),
            'beds': prop.get('beds'),
            'baths': prop.get('baths'),
            'sqft': prop.get('sqft'),
        }

        # Add sold date if available
        if 'sold_date' in prop:
            sold_date = prop['sold_date']
            if isinstance(sold_date, datetime):
                formatted_prop['sold_date'] = sold_date.strftime('%m/%d/%Y')

        formatted.append(formatted_prop)

    return formatted

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
