import requests
from bs4 import BeautifulSoup
import pandas as pd


# 1. The "Fake Browser" Shield
headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'
}
data = {"name of the product": [], "price of the product": []}
# 2. Pass the headers into the request!
url = "https://www.flipkart.com/search?q=iphone&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=off&as=off" # (keep the full URL from your code)

# 3. Parse the data
# def fetchandsavetofile(url, path):

print("Knocking on flipkart's door...")
r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.text, 'html.parser')
    # Added encoding="utf-8" to prevent Windows crashing on special characters
#  with open(path, "w", encoding="utf-8") as f:
#         f.write(r.text)
#         print(f"Success! Saved to {path}")
# fetchandsavetofile(url,"fk.html")
# print(soup.prettify())
title_elements = soup.select("div.RG5Slk")
for title in title_elements:
    # 3. Extract the clean text safely
    clean_title = title.get_text(strip=True)
    # print(clean_title)
    
price_elements = soup.select("div.hZ3P6w.DeU9vF")
for price in price_elements:
    clean_title = price.get_text(strip=True)
    # print(clean_title)
    data["price of the product"].append(price.get_text(strip=True))
df = pd.DataFrame.from_dict(data)
df.to_csv("data.csv",index=False)
print("file saved !")
    