import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_total_pages(base_url):
    """
    Get the total number of pages from the website
    Returns: Total number of pages
    """
    try:
        response = requests.get(base_url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find pagination info
        pager = soup.find('ul', class_='pager')
        if pager:
            current_page = pager.find('li', class_='current')
            if current_page:
                # Extract total pages from text like "Page 1 of 50"
                page_text = current_page.text.strip()
                if 'of' in page_text:
                    total_pages = int(page_text.split('of')[1].strip())
                    return total_pages
        
        # If pagination info not found, check if there's a 'next' button
        next_button = soup.find('li', class_='next')
        if next_button:
            # If there's a next button but no page info, we need to find the actual total pages
            # by checking the last page number from the pagination links
            return find_total_pages_by_navigation(base_url)
        
        # If no pagination found, assume single page
        logger.info("No pagination detected, assuming single page")
        return 1
        
    except Exception as e:
        logger.error(f"Error getting total pages: {e}")
        return 1

def find_total_pages_by_navigation(base_url):
    """
    Find total pages by navigating through pagination links when explicit count is not available
    Returns: Total number of pages
    """
    try:
        response = requests.get(base_url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for all pagination links to find the highest page number
        pager = soup.find('ul', class_='pager')
        if pager:
            # Find all page links
            page_links = pager.find_all('a')
            max_page = 1
            
            for link in page_links:
                href = link.get('href', '')
                if 'page-' in href:
                    # Extract page number from URL like 'page-50.html'
                    try:
                        page_num = int(href.split('page-')[1].split('.html')[0])
                        if page_num > max_page:
                            max_page = page_num
                    except (IndexError, ValueError):
                        continue
            
            if max_page > 1:
                logger.info(f"Found {max_page} pages by analyzing pagination links")
                return max_page
        
        # If still not found, try to navigate to find the last page
        logger.warning("Could not determine total pages from pagination, using fallback method")
        return find_last_page_by_trying(base_url)
        
    except Exception as e:
        logger.error(f"Error finding total pages by navigation: {e}")
        return 50  # Fallback to reasonable default

def find_last_page_by_trying(base_url):
    """
    Find the last page by trying successive page numbers until 404
    Returns: Total number of pages
    """
    catalog_url = f"{base_url}/catalogue"
    max_page = 1
    
    # Try pages incrementally until we find one that doesn't exist
    for page_num in range(2, 200):  # Reasonable upper limit
        page_url = f"{catalog_url}/page-{page_num}.html"
        try:
            response = requests.get(page_url)
            if response.status_code == 404:
                break
            elif response.status_code == 200:
                max_page = page_num
                # Add small delay to be respectful
                import time
                time.sleep(0.5)
            else:
                break
        except Exception:
            break
    
    logger.info(f"Found {max_page} pages by trying successive page numbers")
    return max_page

def scrape_books_from_page(url, base_url):
    """
    Scrape book data from a specific page
    Returns: List of book dictionaries
    """
    books_data = []
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        books = soup.find_all('article', class_='product_pod')
        
        logger.info(f"Found {len(books)} books on page: {url}")
        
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
        
        return books_data
        
    except requests.RequestException as e:
        logger.error(f"Error fetching page {url}: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error during scraping page {url}: {e}")
        return []

def scrape_books():
    """
    Scrape book data from http://books.toscrape.com with dynamic pagination
    Returns: DataFrame with book data (title, price, rating, url)
    """
    base_url = "http://books.toscrape.com"
    catalog_url = f"{base_url}/catalogue"
    all_books_data = []
    
    try:
        # Get total number of pages
        total_pages = get_total_pages(base_url)
        logger.info(f"Total pages to scrape: {total_pages}")
        
        # Scrape each page
        for page_num in range(1, total_pages + 1):
            if page_num == 1:
                page_url = base_url
            else:
                page_url = f"{catalog_url}/page-{page_num}.html"
            
            books_data = scrape_books_from_page(page_url, base_url)
            all_books_data.extend(books_data)
            
            # Add a small delay to be respectful to the server
            import time
            time.sleep(1)
        
        logger.info(f"Successfully scraped {len(all_books_data)} books from {total_pages} pages")
        return pd.DataFrame(all_books_data)
        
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