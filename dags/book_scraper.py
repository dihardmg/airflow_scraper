import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def scrape_books():
    """
    Scrape book data from http://books.toscrape.com
    Returns: DataFrame with book data (title, price, rating, url)
    """
    base_url = "http://books.toscrape.com"
    books_data = []
    
    try:
        # Send GET request to the main page
        response = requests.get(base_url)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all book containers
        books = soup.find_all('article', class_='product_pod')
        
        logger.info(f"Found {len(books)} books on the page")
        
        for book in books:
            try:
                # Extract title
                title = book.h3.a['title']
                
                # Extract price
                price_text = book.find('p', class_='price_color').text
                price = float(price_text.replace('£', ''))
                
                # Extract rating (convert text to number)
                rating_text = book.find('p', class_='star-rating')['class'][1]
                rating_map = {
                    'One': 1,
                    'Two': 2,
                    'Three': 3,
                    'Four': 4,
                    'Five': 5
                }
                rating = rating_map.get(rating_text, 0)
                
                # Extract URL
                book_url = base_url + '/' + book.h3.a['href']
                
                books_data.append({
                    'title': title,
                    'price': price,
                    'rating': rating,
                    'url': book_url,
                    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                
            except Exception as e:
                logger.warning(f"Error extracting data for a book: {e}")
                continue
        
        logger.info(f"Successfully scraped {len(books_data)} books")
        return pd.DataFrame(books_data)
        
    except requests.RequestException as e:
        logger.error(f"Error fetching the website: {e}")
        return pd.DataFrame()
    except Exception as e:
        logger.error(f"Unexpected error during scraping: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Test the scraper
    books_df = scrape_books()
    if not books_df.empty:
        print("Scraped Books Data:")
        print(books_df.head())
        print(f"\nTotal books scraped: {len(books_df)}")
    else:
        print("No data was scraped")