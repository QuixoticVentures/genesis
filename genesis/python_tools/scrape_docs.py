import json
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

def extract_data(driver):
    data = {}
    try:
        element = driver.find_element(By.XPATH, "//a[contains(text(),'Docs')]")

        element.click()

        element = driver.find_element(By.XPATH, "//a[contains(text(),'API Reference')]")
        element.click()

        endpoints = []
        endpoints_elements = driver.find_elements(By.XPATH, "//h2[@class='x-panel-header']")
        for endpoint in endpoints_elements:
            endpoint_data = {}
            endpoint_data["title"] = endpoint.text
            endpoint_data["description"] = endpoint.find_element(By.XPATH, "./following-sibling::p[1]").text
            endpoint_data["parameters"] = []

            parameters_elements = endpoint.find_elements(By.XPATH, "./following-sibling::table[1]//tr")
            for parameter in parameters_elements:
                parameter_data = {}
                try:
                    parameter_data["name"] = parameter.find_element(By.XPATH, ".//td[1]").text
                except NoSuchElementException:
                    continue

                try:
                    parameter_data["type"] = parameter.find_element(By.XPATH, ".//td[2]").text
                except NoSuchElementException:
                    parameter_data["type"] = ""

                try:
                    parameter_data["description"] = parameter.find_element(By.XPATH, ".//td[3]").text
                except NoSuchElementException:
                    parameter_data["description"] = ""

                endpoint_data["parameters"].append(parameter_data)

            endpoints.append(endpoint_data)

        data["endpoints"] = endpoints
    except NoSuchElementException:
        data["endpoints"] = []

    return data

def save_data_to_json(data, file_name):
    with open(file_name, "w") as file:
        json.dump(data, file)

def scrape_website(url, output_file_name):
    options = webdriver.FirefoxOptions()
    options.add_argument('-headless')
    driver = webdriver.Firefox(options=options)

    try:
        driver.get(url)
        scraped_data = extract_data(driver)
        save_data_to_json(scraped_data, output_file_name)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    website_url = "https://developer.provenance.io/"
    output_file_name = "output.json"
    scrape_website(website_url, output_file_name)
