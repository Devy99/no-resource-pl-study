import os, uuid, requests, markdownify
from markdownify import markdownify

def get_html_content(url):
    response = requests.get(url)
    if response.status_code == 200:
        return response.text
    else:
        raise Exception(f"Failed to fetch content from {url}. Status code: {response.status_code}")
    

if __name__ == "__main__":
    gleam_doc_dir = "gleam_docs"
    os.makedirs(gleam_doc_dir, exist_ok=True)

    #####################################################################################
    #### Download Gleam basics documentation from https://tour.gleam.run/everything/ ####
    #####################################################################################

    urls = [
        "https://tour.gleam.run/everything/",
    ]
    for url in urls:
        html_content = get_html_content(url)
        markdown_content = markdownify(html_content, heading_style="ATX")

        # Split the markdown_content into chapters
        chapters = markdown_content.split("[##")
        for idx, chapter in enumerate(chapters):
            chapter_title = chapter.strip().lower().split("]")[0]
            chapter_title = chapter_title.replace(" ", "_").replace(":", "").replace("'", "")
            chapter = f"[##{chapter}"

            if os.path.exists(f"{gleam_doc_dir}/{chapter_title}.md"):
                chapter_title = f"{chapter_title}_{uuid.uuid4().hex[:8]}"

            with open(f"{gleam_doc_dir}/{chapter_title}.md", "w") as f:
                f.write(chapter)
                print(f"Saved {chapter_title}.md")


    ####################################
    #### Download Gleam cheatsheets #### 
    ####################################

    urls = [
        f"https://gleam.run/cheatsheets/gleam-for-{lang}-users/" for lang in ["elixir", "erlang", "elm", "php", "python", "rust"]
        ]
    
    for url in urls:
        html_content = get_html_content(url)
        markdown_content = markdownify(html_content, heading_style="ATX")

        chapters = markdown_content.split("\n## ")
        for idx, chapter in enumerate(chapters[1:]):
            first_line = chapter.strip().split("\n")[0]
            chapter_title = first_line.strip().lower()
            chapter_title = chapter_title.replace(" ", "_").replace(":", "").replace("'", "")
            chapter = f"## {chapter}"

            if os.path.exists(f"{gleam_doc_dir}/{chapter_title}.md"):
                chapter_title = f"{chapter_title}_{uuid.uuid4().hex[:8]}"

            with open(f"{gleam_doc_dir}/{chapter_title}.md", "w") as f:
                f.write(chapter)
                print(f"Saved {chapter_title}.md")

    ####################################
    #### Download Gleam libraries   #### 
    ####################################

    url = "https://hexdocs.pm/gleam_stdlib"
    modules = [
        "gleam/bit_array",
        "gleam/bool",
        "gleam/bytes_tree",
        "gleam/dict",
        "gleam/dynamic",
        "gleam/dynamic/decode",
        "gleam/float",
        "gleam/function",
        "gleam/int",
        "gleam/io",
        "gleam/list",
        "gleam/option",
        "gleam/order",
        "gleam/pair",
        "gleam/result",
        "gleam/set",
        "gleam/string",
        "gleam/string_tree",
        "gleam/uri",
    ]

    for module in modules:
        print(f"Processing {module}...")
        module_name = module.split("/")[-1]
        html_content = get_html_content(url + "/" + module + ".html")

        markdown_content = markdownify(html_content, heading_style="ATX")
        markdown_content = markdown_content.split(f"# [gleam/")[1]
        markdown_content = "# [gleam/" + markdown_content

        output_filepath = f"{gleam_doc_dir}/{module_name}.md"
        if os.path.exists(output_filepath):
            output_filepath = f"{gleam_doc_dir}/{module_name}_{uuid.uuid4().hex[:8]}.md"

        with open(output_filepath, "w") as f:
            f.write(markdown_content)
            f.write("\n")

    ######################################## 
    #### Download Gleam language server #### 
    ######################################## 

    url = "https://gleam.run/language-server/"
    html_content = get_html_content(url)
    markdown_content = markdownify(html_content, heading_style="ATX")

    chapters = markdown_content.split("##")
    for idx, chapter in enumerate(chapters):
        chapter_title = f"chapter_{idx+1}"
        chapter = f"##{chapter}"

        if os.path.exists(f"{gleam_doc_dir}/{chapter_title}.md"):
            chapter_title = f"{chapter_title}_{uuid.uuid4().hex[:8]}"

        with open(f"{gleam_doc_dir}/{chapter_title}.md", "w") as f:
            f.write(chapter)
            print(f"Saved {chapter_title}.md")

    print(f"Number of chapters: {len(chapters)}")