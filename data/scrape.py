import os
import requests
import re
import json
from bs4 import BeautifulSoup
# <script async src="https://cse.google.com/cse.js?cx=9030908be04924703">
# </script>
# <div class="gcse-search"></div>
def create_folder(name):
    """
    Creates a new folder with the given name if it does not already exist.
    Prints messages indicating whether the folder was created or already exists.

    Args:
        name (str): The name of the folder to create.
    """
    if not os.path.exists(name):
        os.mkdir(name)
        print(f"[+] Created folder: {name}")
    else:
        print(f"[!] Folder '{name}' already exists. Using it.")

def get_image_urls(ingredient, headers):
    """
    Extracts full-resolution public domain image URLs for a given ingredient
    from Google Images search results.

    This function simulates a web browser request to Google Images, parses the
    HTML content, and then uses regular expressions to find and extract
    the direct image URLs, which are often embedded within JavaScript data.

    Args:
        ingredient (str): The name of the ingredient to search for (e.g., "apple").
        headers (dict): A dictionary of HTTP headers, including a User-Agent,
                        to make the request appear as a legitimate browser.

    Returns:
        list: A list of strings, where each string is a full URL to an image.
              Returns an empty list if no URLs are found or an error occurs.
    """
    search_url = "https://www.google.com/search"
    # Parameters for the Google Images search query.
    params = {
        "q": ingredient,         # The search query (the ingredient name)
        "tbm": "isch",           # Specifies an image search ("Type By Media: Image Search")
        "hl": "en",              # Sets the host language to English
        "ijn": "0",              # Image number, typically 0 for the first page of results
        "tbs": "sur:publicdomain" # Filters search results to only show public domain images
    }

    print(f"[>] Searching Google Images for '{ingredient}' (public domain)...")
    try:
        # Send an HTTP GET request to Google Images with the specified headers and parameters.
        # A timeout of 30 seconds is set to prevent the request from hanging indefinitely.
        response = requests.get(search_url, headers=headers, params=params, timeout=30)
        response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
    except requests.exceptions.RequestException as e:
        print(f"[X] Error during search request: {e}")
        return []

    # Parse the HTML content of the response using BeautifulSoup with the lxml parser.
    soup = BeautifulSoup(response.text, "lxml")

    try:
        # Google Images often embeds image data within <script> tags,
        # specifically in a JavaScript variable or function call like AF_initDataCallback.
        # We select all script tags.
        script_tags = soup.select('script')

        # Use a regular expression to find the content of AF_initDataCallback function calls.
        # This function typically contains the structured data including image URLs.
        # We join all found matches into a single string.
        matched_data = "".join(re.findall(r"AF_initDataCallback\(([^<]+?)\);", str(script_tags)))

        # The matched data is a string representation of a JavaScript object/array.
        # We need to convert it to a JSON-safe format.
        # json.dumps followed by json.loads is used here to ensure it's a valid JSON string
        # that can then be parsed. This step might be redundant if matched_data is already clean JSON.
        matched_data_json = json.loads(json.dumps(matched_data))

        # Further narrow down the data to the section that specifically contains the image grid information.
        # This regex looks for a specific key ("b-GRID_STATE0") and ends before "sideChannel: {}"
        # which helps isolate the relevant image data structure.
        grid_data = re.findall(r'\"b-GRID_STATE0\"(.*)sideChannel:\s?{}}', matched_data_json)
        if not grid_data:
            print("[!] Failed to locate image grid data. Google's page structure might have changed.")
            return []

        # Clean the extracted grid data. This regex removes specific patterns
        # (like thumbnail URLs that start with 'https://encrypted-tbn0.gstatic.com/images')
        # to simplify the extraction of full-resolution URLs.
        cleaned = re.sub(
            r'\[\"(https\:\/\/encrypted-tbn0\.gstatic\.com\/images\?.*?)\",\d+,\d+\]',
            '',
            str(grid_data)
        )

        # Extract the full resolution URLs using another regular expression.
        # This regex looks for patterns like ',"https://example.com/image.jpg",width,height'
        # and captures the URL part.
        raw_urls = re.findall(r"(?:'|,),\[\"(https:|http.*?)\",\d+,\d+\]", cleaned)

        # Decode any escaped characters in the URLs. Google sometimes escapes URLs
        # within its JavaScript data (e.g., '\u002F' for '/').
        decoded_urls = [
            bytes(bytes(url, "ascii").decode("unicode-escape"), "ascii").decode("unicode-escape")
            for url in raw_urls
        ]
        return decoded_urls
    except Exception as e:
        # Catch any exceptions that occur during parsing (e.g., JSON decoding errors, regex issues).
        print(f"[X] Error parsing image URLs: {e}")
        return []

def download_images(urls, folder_name, max_count=15):
    """
    Downloads images from a list of URLs into a specified folder.
    Limits the number of downloaded images to `max_count`.

    Args:
        urls (list): A list of image URLs to download.
        folder_name (str): The name of the folder where images will be saved.
        max_count (int, optional): The maximum number of images to download. Defaults to 15.
    """
    count = 0
    for idx, url in enumerate(urls):
        # Stop downloading if the maximum count is reached.
        if count >= max_count:
            print(f"[!] Reached maximum download count of {max_count}.")
            break
        try:
            print(f"[>] Attempting to download: {url}")
            # Send a GET request to download the image content.
            # A timeout of 10 seconds is set for each image download.
            res = requests.get(url, timeout=10)
            # Check if the request was successful (HTTP status code 200).
            if res.status_code == 200:
                # Determine the file extension from the URL.
                # This is a basic attempt; more robust parsing might be needed for complex URLs.
                file_extension = url.split('.')[-1].split('?')[0].split('#')[0]
                if not file_extension or len(file_extension) > 5 or '/' in file_extension: # Basic validation
                    file_extension = 'jpg' # Default to jpg if extension is problematic or not found

                # Construct the full path for saving the image.
                # Images are named sequentially (e.g., 0.jpg, 1.jpg).
                image_path = os.path.join(folder_name, f"{idx}.{file_extension}")

                # Open the file in binary write mode ('wb') and save the image content.
                with open(image_path, "wb") as f:
                    f.write(res.content)
                print(f"[✓] Saved image: {image_path}")
                count += 1 # Increment the count of successfully downloaded images
            else:
                print(f"[!] Failed to download {url} (Status: {res.status_code})")
        except requests.exceptions.RequestException as e:
            # Catch network-related errors during download.
            print(f"[X] Error downloading {url}: {e}")
        except IOError as e:
            # Catch file I/O errors during saving.
            print(f"[X] Error saving image {url}: {e}")
        except Exception as e:
            # Catch any other unexpected errors.
            print(f"[X] An unexpected error occurred for {url}: {e}")

    print(f"[✓] Successfully downloaded {count} images.")

def main():
    """
    Main function to orchestrate the image downloading process.
    Prompts the user for an ingredient, creates a folder, fetches URLs,
    and then downloads the images.
    """
    # Get the ingredient name from the user, removing leading/trailing whitespace.
    ingredient = input("Enter ingredient name: ").strip()
    if not ingredient:
        print("No input provided. Exiting.")
        return

    # Create a folder name by replacing spaces with underscores and converting to lowercase.
    folder_name = ingredient.replace(" ", "_").lower()
    create_folder(folder_name)

    # Define HTTP headers to mimic a web browser. This is crucial for successful scraping.
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/103.0.5060.114 Safari/537.36"
        )
    }

    # Get the list of image URLs for the given ingredient.
    urls = get_image_urls(ingredient, headers)
    if not urls:
        print("[X] No image URLs found. Please check the ingredient name or try again later.")
        return

    # Download the images using the fetched URLs into the created folder.
    # The default max_count of 15 will be used.
    download_images(urls, folder_name)

if __name__ == "__main__":
    # This ensures that main() is called only when the script is executed directly,
    # not when imported as a module.
    main()
