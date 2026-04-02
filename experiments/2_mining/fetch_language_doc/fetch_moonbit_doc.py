from markdownify import markdownify
from bs4 import BeautifulSoup as bs
from playwright.sync_api import sync_playwright
import os, uuid, requests, subprocess

def render_html_content(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        page.wait_for_load_state("networkidle")
        content = page.content() 
        browser.close()
        return content

def get_html_content(url):
    response = requests.get(url)
    if response.status_code == 200:
        return response.text
    else:
        raise Exception(f"Failed to fetch content from {url}. Status code: {response.status_code}")
    

if __name__ == "__main__":
    print("Fetching Moonbit documentation...")

    moonbit_doc_dir = "moonbit_docs"
    os.makedirs(moonbit_doc_dir, exist_ok=True)

    #####################################################################################
    #### Download MoonBit course from https://moonbitlang.github.io/moonbit-textbook ####
    #####################################################################################
    
    url = "https://moonbitlang.github.io/moonbit-textbook"
    modules = [
        "development-environments-expressions",
        "functions-lists-recursion",
        "tuples-structs-enums",
        "trees",
        "generics-higher-order-functions",
        "imperative-programming",
        "queues",
        "traits",
        "hash-maps-closures"
    ]

    os.makedirs(moonbit_doc_dir, exist_ok=True)
    for module in modules:
        print(f"Processing {module}...")
        module_name = module.split("/")[-1]
        html_content = get_html_content(url + "/" + module )

        markdown_content = markdownify(html_content, heading_style="ATX")

        output_filepath = f"{moonbit_doc_dir}/{module_name}.md"
        if os.path.exists(output_filepath):
            output_filepath = f"{moonbit_doc_dir}/{module_name}_{uuid.uuid4().hex[:8]}.md"
        
        with open(output_filepath, "w") as f:
            f.write(markdown_content)
            f.write("\n")


    ########################################
    #### Download MoonBit documentation ####
    ########################################

    url = "https://docs.moonbitlang.com/en/latest/language/"
    modules = [
        "introduction",
        "fundamentals",
        "methods",
        "error-handling",
        "packages",
        "tests",
        "docs",
        "ffi",
        "derive",
        "async-experimental"
    ]

    for module in modules:
        print(f"Processing {module}...")
        module_name = module.split("/")[-1]
        html_content = get_html_content(url + "/" + module + ".html")

        output_filepath = f"{moonbit_doc_dir}/{module_name}.md"
        if os.path.exists(output_filepath):
            output_filepath = f"{moonbit_doc_dir}/{module_name}_{uuid.uuid4().hex[:8]}.md"

        markdown_content = markdownify(html_content, heading_style="ATX")
        with open(output_filepath, "w") as f:
            f.write(markdown_content)
            f.write("\n")


    ####################################
    #### Download MoonBit libraries ####
    ####################################

    url = "https://mooncakes.io/docs/moonbitlang/core"
    content = render_html_content(url)

    soup = bs(content, "html.parser")
    elements = soup.find_all("div", class_="hover:bg-gray-100 px-2 py-1 rounded text-sm flex")
    modules = []
    for element in elements:
        modules.append(element.get_text(strip=True))

    print(f"Found {len(modules)} modules in MoonBit libraries.")

    modules = list(set(modules))
    modules.sort()

    for module in modules:
        print(f"Processing {module}...")
        module_name = module.split("/")[-1]
        html_content = render_html_content(url + "/" + module )

        output_filepath = f"{moonbit_doc_dir}/{module_name}.md"
        if os.path.exists(output_filepath):
            output_filepath = f"{moonbit_doc_dir}/{module_name}_{uuid.uuid4().hex[:8]}.md"

        markdown_content = markdownify(html_content, heading_style="ATX")
        with open(output_filepath, "w") as f:
            f.write(markdown_content)
            f.write("\n")
