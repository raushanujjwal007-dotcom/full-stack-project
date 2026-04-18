import requests
from bs4 import BeautifulSoup
import time


BASE_URL = "https://books.toscrape.com"


def scrape_books(max_pages=5):
    """
    Scrapes books from books.toscrape.com
    Returns a list of book dictionaries.
    max_pages: how many pages to scrape (each page has 20 books)
    """
    all_books = []
    page = 1

    while page <= max_pages:
        url = f"{BASE_URL}/catalogue/page-{page}.html"
        print(f"Scraping page {page}...")

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()  
        except requests.RequestException as e:
            print(f"Failed to fetch page {page}: {e}")
            break

        soup = BeautifulSoup(response.text, 'html.parser')
        book_cards = soup.select('article.product_pod')

        if not book_cards:
            break 

        for card in book_cards:
            book = parse_book_card(card)
            if book:
                all_books.append(book)

        page += 1
        time.sleep(1)  

    return all_books


def parse_book_card(card):
    """
    Extracts book info from a single book card HTML element.
    Returns a dictionary with book data.
    """
    try:
        
        title_tag = card.select_one('h3 a')
        title = title_tag['title'] if title_tag else 'Unknown'


        relative_url = title_tag['href'].replace('../', '') if title_tag else ''
        book_url = f"{BASE_URL}/catalogue/{relative_url}"

        
        rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
        rating_tag = card.select_one('p.star-rating')
        rating_word = rating_tag['class'][1] if rating_tag else 'Zero'
        rating = rating_map.get(rating_word, 0)

        # Get cover image
        img_tag = card.select_one('img.thumbnail')
        img_url = BASE_URL + '/' + img_tag['src'].replace('../', '') if img_tag else ''

        
        description = scrape_book_detail(book_url)

        return {
            'title': title,
            'author': 'Unknown',   
            'rating': rating,
            'reviews_count': 0,
            'description': description,
            'book_url': book_url,
            'cover_image_url': img_url,
        }

    except Exception as e:
        print(f"Error parsing book card: {e}")
        return None


def scrape_book_detail(url):
    """
    Fetches the detail page of a book to get its description.
    """
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')

       
        desc_tag = soup.select_one('#product_description ~ p')
        if desc_tag:
            return desc_tag.text.strip()
        return ""

    except Exception:
        return ""