from datetime import datetime, timedelta
import statistics

class CompAnalyzer:
    def __init__(self, time_period_months=12, price_tolerance=0.10):
        """
        Initialize comp analyzer
        time_period_months: How far back to look for comps (default 12 months)
        price_tolerance: Percentage tolerance for price matching (default 10% = 0.10)
        """
        self.time_period_months = time_period_months
        self.price_tolerance = price_tolerance

    def filter_by_date(self, properties, months_back=None):
        """Filter properties by sold date"""
        if months_back is None:
            months_back = self.time_period_months

        cutoff_date = datetime.now() - timedelta(days=months_back * 30)
        filtered = []

        for prop in properties:
            sold_date = prop.get('sold_date', datetime.now())
            if sold_date >= cutoff_date:
                filtered.append(prop)

        return filtered

    def filter_by_location(self, properties, target_zip=None, radius_miles=5):
        """
        Filter properties by location
        For prototype, we'll assume same zip = same location
        In production, this would use actual geographic distance
        """
        # For now, just return all (assuming scraper already filtered by zip)
        return properties

    def filter_by_features(self, properties, beds=None, baths=None, sqft_range=None):
        """
        Filter properties by features
        beds: exact match or None
        baths: exact match or None
        sqft_range: tuple (min, max) or None
        """
        filtered = properties.copy()

        if beds is not None:
            filtered = [p for p in filtered if p.get('beds') == beds]

        if baths is not None:
            filtered = [p for p in filtered if p.get('baths') == baths]

        if sqft_range is not None:
            min_sqft, max_sqft = sqft_range
            filtered = [p for p in filtered if min_sqft <= p.get('sqft', 0) <= max_sqft]

        return filtered

    def calculate_comp_price(self, sold_properties, method='median'):
        """
        Calculate comp price from sold properties
        method: 'median', 'mean', or 'average'
        """
        if not sold_properties:
            return None

        prices = [p['price'] for p in sold_properties if 'price' in p]

        if not prices:
            return None

        if method == 'median':
            return statistics.median(prices)
        elif method in ['mean', 'average']:
            return statistics.mean(prices)
        else:
            return statistics.median(prices)

    def filter_inventory_by_comp(self, inventory, comp_price, tolerance=None):
        """
        Filter current inventory based on comp price and tolerance
        tolerance: percentage (e.g., 0.10 for 10%)
        """
        if tolerance is None:
            tolerance = self.price_tolerance

        if comp_price is None:
            return inventory

        min_price = comp_price * (1 - tolerance)
        max_price = comp_price * (1 + tolerance)

        filtered = [
            p for p in inventory
            if min_price <= p.get('price', 0) <= max_price
        ]

        return filtered

    def analyze_market(self, sold_properties, current_inventory, config=None):
        """
        Complete market analysis
        config: dict with optional parameters
            - time_period_months: int
            - price_tolerance: float
            - beds: int
            - baths: float
            - sqft_range: tuple (min, max)
        """
        if config is None:
            config = {}

        # Extract config parameters
        time_period = config.get('time_period_months', self.time_period_months)
        tolerance = config.get('price_tolerance', self.price_tolerance)
        beds = config.get('beds')
        baths = config.get('baths')
        sqft_range = config.get('sqft_range')

        # Filter sold properties (comps)
        comps = self.filter_by_date(sold_properties, time_period)

        # Apply feature filters if specified
        if beds or baths or sqft_range:
            comps = self.filter_by_features(comps, beds, baths, sqft_range)

        # Calculate comp price
        comp_price = self.calculate_comp_price(comps)

        # Filter current inventory
        if comp_price:
            filtered_inventory = self.filter_inventory_by_comp(
                current_inventory,
                comp_price,
                tolerance
            )
        else:
            filtered_inventory = []

        # Calculate statistics
        comp_count = len(comps)
        inventory_count = len(current_inventory)
        filtered_count = len(filtered_inventory)

        comp_prices = [p['price'] for p in comps if 'price' in p]
        inventory_prices = [p['price'] for p in filtered_inventory if 'price' in p]

        analysis = {
            'comp_price': comp_price,
            'comp_count': comp_count,
            'total_inventory': inventory_count,
            'filtered_inventory_count': filtered_count,
            'price_range': {
                'min': comp_price * (1 - tolerance) if comp_price else None,
                'max': comp_price * (1 + tolerance) if comp_price else None,
            },
            'comps': comps,
            'filtered_inventory': filtered_inventory,
            'config': {
                'time_period_months': time_period,
                'price_tolerance_pct': tolerance * 100,
                'beds': beds,
                'baths': baths,
                'sqft_range': sqft_range,
            },
            'stats': {
                'comp_min': min(comp_prices) if comp_prices else None,
                'comp_max': max(comp_prices) if comp_prices else None,
                'comp_median': statistics.median(comp_prices) if comp_prices else None,
                'inventory_min': min(inventory_prices) if inventory_prices else None,
                'inventory_max': max(inventory_prices) if inventory_prices else None,
            }
        }

        return analysis

    def get_summary(self, analysis):
        """Generate human-readable summary"""
        summary = []

        comp_price = analysis['comp_price']
        if comp_price:
            summary.append(f"Comp Price: ${comp_price:,.0f}")

        config = analysis['config']
        summary.append(f"Time Period: {config['time_period_months']} months")
        summary.append(f"Price Tolerance: {config['price_tolerance_pct']:.0f}%")

        price_range = analysis['price_range']
        if price_range['min'] and price_range['max']:
            summary.append(f"Price Range: ${price_range['min']:,.0f} - ${price_range['max']:,.0f}")

        summary.append(f"Comps Found: {analysis['comp_count']}")
        summary.append(f"Total Inventory: {analysis['total_inventory']}")
        summary.append(f"Matching Inventory: {analysis['filtered_inventory_count']}")

        return '\n'.join(summary)
