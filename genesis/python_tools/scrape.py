import json
from bs4 import BeautifulSoup, NavigableString
from selenium import webdriver
from selenium.webdriver.firefox.options import Options

def get_documentation(url):
    # Configure the headless browser
    firefox_options = Options()
    firefox_options.add_argument("--headless")
    browser = webdriver.Firefox(options=firefox_options)

    # Load the dynamic content of the provided URL
    browser.get(url)
    dynamic_html = browser.page_source

    # Parse the HTML content
    soup = BeautifulSoup(dynamic_html, 'html.parser')

    # Find the main documentation container (you'll need to update the selector according to the website's structure)
    main_container = soup.select_one('.main-wrapper mainWrapper_z2l0 docsWrapper_BCFX')

    if main_container:
        # Extract the documentation content
        content = extract_content(main_container)

        # Clean and process the extracted content
        cleaned_content = clean_content(content)

        # Save the documentation content as a JSON file
        save_to_json(cleaned_content, "documentation_output.json")
    else:
        print("Unable to find the documentation container.")

    # Close the browser
    browser.quit()

def extract_content(container):
    # Extract the content (you'll need to update the selectors according to the website's structure)
    headers = container.select('h1, h2, h3, h4, h5, h6')
    paragraphs = container.select('p')
    code_blocks = container.select('pre')

    # Combine the extracted content sequentially
    content = []
    for element in container.descendants:
        if isinstance(element, NavigableString):
            continue

        if element in headers:
            content.append({
                'header': element.text.strip(),
                'paragraph': '',
                'code_block': ''
            })
        elif element in paragraphs:
            content.append({
                'header': '',
                'paragraph': element.text.strip(),
                'code_block': ''
            })
        elif element in code_blocks:
            content.append({
                'header': '',
                'paragraph': '',
                'code_block': element.text.strip()
            })

    return content

def clean_content(content):
    # Clean and process the content as needed
    cleaned_content = []
    for item in content:
        cleaned_item = {
            'header': item['header'].replace('\n', ' '),
            'paragraph': item['paragraph'].replace('\n', ' '),
            'code_block': item['code_block'].replace('\n', ' ')
        }
        cleaned_content.append(cleaned_item)

    return cleaned_content

def save_to_json(data, filename):
    with open(filename, 'w') as json_file:
        json.dump(data, json_file, indent=4)

if __name__ == '__main__':
    hyperlink = input("Please enter the hyperlink: ")
    get_documentation(hyperlink)
