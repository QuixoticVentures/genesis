import requests
from bs4 import BeautifulSoup
import re
import time
import json
from pymdownx import markdown

def get_soup(url, retries=3, delay=5):
    for i in range(retries):
        try:
            response = requests.get(url)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.exceptions.RequestException as e:
            if i == retries - 1:
                print(f'Error: Failed to fetch {url} after {retries} attempts. Skipping.')
                return None
            print(f'Error: {e}. Retrying in {delay} seconds...')
            time.sleep(delay)

def get_doc_links(soup):
    links = []
    for link in soup.find_all('a', href=True):
        href = link['href']
        if re.match(r'^/docs/', href) and href not in links:
            links.append(href)
    return links

def get_doc_content(url):
    # Fetch the JSON content of the documentation page
    content_url = f'https://supabase.io/docs/api/content{url}'
    response = requests.get(content_url)
    content_json = json.loads(response.text)

    # Extract the Markdown content
    markdown_content = content_json.get("content", "")

    # Convert the Markdown content to HTML and parse it with BeautifulSoup
    html_content = markdown.markdown(markdown_content)
    content_soup = BeautifulSoup(html_content, 'html.parser')

    # Extract the text from the HTML content
    return content_soup.get_text()

base_url = 'https://supabase.io'
start_url = f'{base_url}/docs'

start_soup = get_soup(start_url)
doc_links = get_doc_links(start_soup)

docs = {}

for index, link in enumerate(doc_links):
    full_url = f'{base_url}{link}'
    print(f'Scraping page {index + 1}/{len(doc_links)}: {full_url}')
    content = get_doc_content(full_url)
    if content is not None:
        docs[link] = content
    else:
        print(f'Warning: Content not found for {full_url}')

print('Scraping completed.')
