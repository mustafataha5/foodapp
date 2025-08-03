import os
import requests
from dotenv import load_dotenv
import time # Import time for adding delays

# Load API credentials from .env file
load_dotenv()
API_KEY = os.getenv("Google_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")

def create_folder(folder_name):
    """
    Creates a new folder with the given name if it does not already exist.
    Prints messages indicating whether the folder was created or already exists.

    Args:
        folder_name (str): The name of the folder to create.
    """
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"[+] Created folder: {folder_name}")
    else:
        print(f"[!] Folder '{folder_name}' already exists.")

def search_images(query, max_results=10): # Max results per API call is 10
    """
    Searches for images using the Google Custom Search API.
    Allows for customization of image search parameters.

    Args:
        query (str): The search query (e.g., "apple").
        max_results (int): The number of results to request (max 10 per API call).

    Returns:
        list: A list of image URLs.
    """
    print(f"[>] Searching for images of '{query}' using Google API...")

    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "q": query,
        "cx": SEARCH_ENGINE_ID,
        "key": API_KEY,
        "searchType": "image",
        # --- Image Filtering Options ---
        # Uncomment and modify these lines to refine your search results.
        # Remember to check image licenses if you remove or change the 'rights' filter.

        # 1. Licensing (IMPORTANT: Comment out or change for broader results)
        # "rights": "cc_publicdomain", # Current: Only public domain images
        # "rights": "cc_attribute",    # Example: Images requiring attribution
        # "rights": "cc_sharealike",   # Example: Images allowing modification if new work is same license

        # 2. Image Size
        # "imgSize": "large",          # Example: "icon", "small", "medium", "large", "xlarge", "xxlarge", "huge"

        # 3. Image Type
        # "imgType": "photo",          # Example: "face", "photo", "clipart", "lineart", "animated", "stock"

        # 4. Image Color Type
        # "imgColorType": "color",     # Example: "color", "gray", "mono", "trans" (transparent background)

        # 5. Image Dominant Color
        # "imgDominantColor": "green", # Example: "black", "blue", "brown", "gray", "green", "orange", "pink",
                                      #          "purple", "red", "teal", "white", "yellow"

        "num": max_results # Number of results per request (max 10 for Custom Search API)
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status() # Raise an exception for HTTP errors (4xx or 5xx)
        data = response.json()
        image_urls = [item["link"] for item in data.get("items", [])]
        print(f"[✓] Found {len(image_urls)} image URLs.")
        return image_urls
    except requests.exceptions.RequestException as e:
        print(f"[X] Failed to fetch images: {e}")
        return []
    except Exception as e:
        print(f"[X] Unexpected error during API call: {e}")
        return []

def download_images(image_urls, folder_name, max_downloads=15):
    """
    Downloads images from a list of URLs into a specified folder.
    Limits the number of downloaded images to `max_downloads`.

    Args:
        image_urls (list): A list of image URLs to download.
        folder_name (str): The name of the folder where images will be saved.
        max_downloads (int, optional): The maximum number of images to download. Defaults to 15.
    """
    print(f"[>] Downloading up to {max_downloads} images into '{folder_name}'...")
    downloaded = 0
    for idx, url in enumerate(image_urls):
        if downloaded >= max_downloads:
            print(f"[!] Reached maximum download count of {max_downloads}.")
            break
        try:
            # Extract file extension from the URL.
            # This is a more robust way to get the extension, handling query parameters.
            ext = url.split('.')[-1].split('?')[0].split('#')[0]
            # Basic validation for common image extensions.
            if ext.lower() not in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg']:
                ext = 'jpg' # Default to jpg if extension is not recognized or missing

            image_path = os.path.join(folder_name, f"{idx + 1}.{ext}")
            
            print(f"[>] Attempting to download: {url}")
            res = requests.get(url, timeout=10)
            res.raise_for_status() # Raise an exception for HTTP errors

            with open(image_path, "wb") as f:
                f.write(res.content)
            print(f"[✓] Downloaded: {image_path}")
            downloaded += 1
            time.sleep(0.1) # Small delay to be polite to the server

        except requests.exceptions.RequestException as e:
            print(f"[X] Failed to download {url}: {e}")
        except IOError as e:
            print(f"[X] Error saving image {image_path}: {e}")
        except Exception as e:
            print(f"[X] An unexpected error occurred for {url}: {e}")

    if downloaded == 0:
        print("[X] No images were successfully downloaded.")
    else:
        print(f"[✓] Successfully downloaded {downloaded} image(s).")

def main():
    """
    Main function to orchestrate the image downloading process.
    Prompts the user for an ingredient, creates a folder, fetches URLs,
    and then downloads the images.
    """
    ingredient = input("Enter the ingredient to search for: ").strip()
    if not ingredient:
        print("[!] No ingredient entered. Exiting.")
        return

    folder_name = ingredient.replace(" ", "_").lower()
    create_folder(folder_name)

    # Note: The Google Custom Search API returns a maximum of 10 results per query.
    # If you need more than 10, you would need to implement pagination using the 'start' parameter.
    # For this script, we'll stick to a single query returning up to 10 images.
    image_urls = search_images(ingredient, max_results=10)
    
    if not image_urls:
        print("[X] No images found.")
        return

    # We download up to 15, even if the API only returned 10.
    download_images(image_urls, folder_name, max_downloads=15)

if __name__ == "__main__":
    main()
