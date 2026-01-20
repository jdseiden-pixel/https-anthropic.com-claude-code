import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import re
from datetime import datetime, timedelta

class PropertyScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def setup_driver(self):
        """Setup Selenium WebDriver for dynamic content"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        return driver

    def scrape_zillow(self, zip_code, status='sold'):
        """
        Scrape Zillow for property data
        status: 'sold' for comps, 'for_sale' for current inventory
        """
        properties = []

        try:
            driver = self.setup_driver()

            # Build Zillow URL
            if status == 'sold':
                url = f"https://www.zillow.com/homes/recently_sold/{zip_code}_rb/"
            else:
                url = f"https://www.zillow.com/homes/for_sale/{zip_code}_rb/"

            driver.get(url)
            time.sleep(3)  # Wait for dynamic content

            # Parse property cards
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            property_cards = soup.find_all('article', {'class': re.compile('.*property-card.*')})

            for card in property_cards[:50]:  # Limit to first 50 for prototype
                try:
                    property_data = self._parse_zillow_card(card)
                    if property_data:
                        properties.append(property_data)
                except Exception as e:
                    continue

            driver.quit()

        except Exception as e:
            print(f"Error scraping Zillow: {e}")

        return properties

    def _parse_zillow_card(self, card):
        """Parse individual Zillow property card"""
        data = {}

        # Price
        price_elem = card.find('span', {'data-test': 'property-card-price'})
        if price_elem:
            price_text = price_elem.text.strip()
            data['price'] = self._parse_price(price_text)

        # Address
        address_elem = card.find('address')
        if address_elem:
            data['address'] = address_elem.text.strip()

        # Beds/Baths/Sqft
        details = card.find_all('span', {'class': re.compile('.*StyledPropertyCardHomeDetailsList.*')})
        for detail in details:
            text = detail.text.strip()
            if 'bd' in text:
                data['beds'] = int(re.search(r'(\d+)', text).group(1))
            elif 'ba' in text:
                data['baths'] = float(re.search(r'([\d.]+)', text).group(1))
            elif 'sqft' in text:
                data['sqft'] = int(re.search(r'([\d,]+)', text.replace(',', '')).group(1))

        # Sale date (for sold properties)
        date_elem = card.find('span', text=re.compile(r'Sold.*'))
        if date_elem:
            data['sold_date'] = self._parse_date(date_elem.text)

        return data if 'price' in data else None

    def scrape_redfin(self, zip_code, status='sold'):
        """
        Scrape Redfin for property data
        status: 'sold' for comps, 'for_sale' for current inventory
        """
        properties = []

        try:
            driver = self.setup_driver()

            # Build Redfin URL
            if status == 'sold':
                url = f"https://www.redfin.com/zipcode/{zip_code}/filter/include=sold-1yr"
            else:
                url = f"https://www.redfin.com/zipcode/{zip_code}"

            driver.get(url)
            time.sleep(3)

            soup = BeautifulSoup(driver.page_source, 'html.parser')
            property_cards = soup.find_all('div', {'class': re.compile('.*HomeCard.*')})

            for card in property_cards[:50]:
                try:
                    property_data = self._parse_redfin_card(card)
                    if property_data:
                        properties.append(property_data)
                except Exception as e:
                    continue

            driver.quit()

        except Exception as e:
            print(f"Error scraping Redfin: {e}")

        return properties

    def _parse_redfin_card(self, card):
        """Parse individual Redfin property card"""
        data = {}

        # Price
        price_elem = card.find('span', {'class': re.compile('.*homecardV2Price.*')})
        if price_elem:
            data['price'] = self._parse_price(price_elem.text)

        # Address
        address_elem = card.find('div', {'class': re.compile('.*address.*')})
        if address_elem:
            data['address'] = address_elem.text.strip()

        # Beds/Baths/Sqft
        stats_elem = card.find('div', {'class': re.compile('.*stats.*')})
        if stats_elem:
            stats_text = stats_elem.text
            beds_match = re.search(r'(\d+)\s*Beds?', stats_text)
            baths_match = re.search(r'([\d.]+)\s*Baths?', stats_text)
            sqft_match = re.search(r'([\d,]+)\s*Sq\.?\s*Ft', stats_text)

            if beds_match:
                data['beds'] = int(beds_match.group(1))
            if baths_match:
                data['baths'] = float(baths_match.group(1))
            if sqft_match:
                data['sqft'] = int(sqft_match.group(1).replace(',', ''))

        return data if 'price' in data else None

    def _parse_price(self, price_text):
        """Convert price text to integer"""
        price_text = price_text.replace('$', '').replace(',', '').replace('+', '')
        match = re.search(r'(\d+)', price_text)
        return int(match.group(1)) if match else None

    def _parse_date(self, date_text):
        """Parse sale date from text"""
        try:
            # Example: "Sold: 12/15/2023"
            date_match = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', date_text)
            if date_match:
                month, day, year = date_match.groups()
                return datetime(int(year), int(month), int(day))
        except:
            pass
        return datetime.now()

    def get_property_data(self, zip_code, source='zillow', status='sold'):
        """
        Main method to get property data
        source: 'zillow' or 'redfin'
        status: 'sold' or 'for_sale'
        """
        if source == 'zillow':
            return self.scrape_zillow(zip_code, status)
        elif source == 'redfin':
            return self.scrape_redfin(zip_code, status)
        else:
            return []
