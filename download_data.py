"""
download_data.py
Helper script to download dataset files from HuggingFace or provided URLs

Note: You'll need to update the URLs based on where the data is hosted
"""
import os
import requests
from pathlib import Path

def download_file(url, output_path):
    """Download a file from URL to output_path"""
    print(f"Downloading {output_path}...")

    response = requests.get(url, stream=True)
    response.raise_for_status()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    print(f"✓ Downloaded {output_path}")

def main():
    """Download all required data files"""

    # Create data directory
    os.makedirs('data', exist_ok=True)

    # URLs for the data files
    # NOTE: Replace these with actual URLs from your course materials
    urls = {
        'embeddings.jsonl': 'URL_TO_EMBEDDINGS_FILE',
        'batch_request_00.jsonl': 'URL_TO_BATCH_00',
        # Add more batch files as needed
    }

    print("=" * 60)
    print("Podcast Recommender Data Downloader")
    print("=" * 60)
    print("\nNOTE: This script requires actual data URLs.")
    print("Please download the following files manually from the course materials:")
    print("\n1. embeddings.jsonl")
    print("2. batch_request_00.jsonl")
    print("3. batch_request_01.jsonl (if available)")
    print("4. Any additional batch_request_*.jsonl files")
    print("\nPlace them in the 'data/' directory.\n")
    print("=" * 60)

    # Uncomment below to actually download if you have URLs
    # for filename, url in urls.items():
    #     if url.startswith('http'):
    #         output_path = os.path.join('data', filename)
    #         try:
    #             download_file(url, output_path)
    #         except Exception as e:
    #             print(f"✗ Error downloading {filename}: {e}")

if __name__ == "__main__":
    main()
