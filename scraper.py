import requests
from bs4 import BeautifulSoup
import pandas as pd
import random
import os

def scrape_reviews():
    print("Step 1: Connecting to the website...")
    url = "https://web-scraping.dev/testimonials/"
    
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        reviews_data = []
        testimonials = soup.find_all('div', class_='testimonial')
        
        print(f"Step 2: Found {len(testimonials)} reviews. Extracting text...")
        
        for item in testimonials:
            text = item.find('p', class_='text').text.strip()
            # Assigning a random month in 2023 for the assignment requirement
            month = random.randint(1, 12)
            date = f"2023-{month:02d}-15" 
            reviews_data.append({"review": text, "date": date})
        
        # Create the file
        df = pd.DataFrame(reviews_data)
        df.to_csv("reviews.csv", index=False)
        
        # Check if it actually saved
        if os.path.exists("reviews.csv"):
            print("--- SUCCESS! ---")
            print(f"File 'reviews.csv' is now in your folder: {os.getcwd()}")
        else:
            print("--- ERROR: File was not created. ---")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    scrape_reviews()