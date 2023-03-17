import requests
from bs4 import BeautifulSoup
import re

def get_soup(url):
    response = requests.get(url)
    return BeautifulSoup(response.content, 'html.parser')

def get_doc_links(soup):
    links = []
    for link in soup.find_all('a', href=True):
        href = link['href']
        if re.match(r'^/docs/', href) and href not in links:
            links.append(href)
    return links

def get_doc_content(url):
    soup = get_soup(url)
    content = soup.find('div', {'class': 'markdown'})
    return content.get_text() if content else None

base_url = 'https://supabase.io'
start_url = f'{base_url}/docs'

start_soup = get_soup(start_url)
doc_links = get_doc_links(start_soup)

docs = {}

for link in doc_links:
    full_url = f'{base_url}{link}'
    content = get_doc_content(full_url)
    docs[link] = content

print(docs)
