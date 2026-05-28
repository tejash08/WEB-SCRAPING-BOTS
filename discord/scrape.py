import discord
from discord.ext import commands
from discord import app_commands
import os
import pandas as pd
from dotenv import load_dotenv
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

load_dotenv()
token = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

# --- 1. THE SCRAPER WITH LIVE CHAT UPDATES ---
async def handle_dialog(dialog):
    await dialog.accept()

async def scrape_amazon(search_query: str, status_message):
    data = {"name of the product": [], "price of the product": []}
    
    # 🔴 LIVE UPDATE 1
    await status_message.edit(content=f"🚀 **Step 1/6:** Launching stealth browser for `{search_query}`...")

    async with Stealth().use_async(async_playwright()) as pw:
        browser = await pw.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        page.on("dialog", handle_dialog)
        
        # 🔴 LIVE UPDATE 2
        await status_message.edit(content=f"🌐 **Step 2/6:** Navigating to Amazon.in and bypassing security checks...")
        
        try:
            await page.goto("https://www.amazon.in/", wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            await status_message.edit(content=f"❌ **Error:** Failed to load Amazon page.")
            return None
            
        # 🔴 LIVE UPDATE 3
        await status_message.edit(content=f"🔍 **Step 3/6:** Amazon loaded! Locating the search bar...")
        
        try:
            search_box = page.locator('#twotabsearchtextbox')
            await search_box.wait_for(state="visible", timeout=15000)
            await search_box.fill(search_query)
            
            # 🔴 LIVE UPDATE 4
            await status_message.edit(content=f"⌨️ **Step 4/6:** Typing `{search_query}` and waiting for results to load...")
            await page.keyboard.press("Enter")
        except Exception as e:
            await status_message.edit(content=f"❌ **Error:** Could not find the search box.")
            await browser.close()
            return None 

        try:
            await page.wait_for_selector('[data-component-type="s-search-result"]', timeout=15000)
            product_containers = await page.locator('[data-component-type="s-search-result"]').all()
            
            # 🔴 LIVE UPDATE 5
            await status_message.edit(content=f"📦 **Step 5/6:** Found **{len(product_containers)}** products! Extracting pricing data (this takes a moment)...")
            
            for product in product_containers:
                try:
                    title_element = product.locator("h2 span").first
                    price_element = product.locator(".a-price-whole").first
                    
                    title_count = await title_element.count()
                    price_count = await price_element.count()
                    
                    product_name = await title_element.inner_text() if title_count > 0 else "N/A"
                    price = await price_element.inner_text() if price_count > 0 else "N/A"
                    
                    data["name of the product"].append(product_name)
                    data["price of the product"].append(price)
                except Exception:
                    pass
        except Exception as e:
            pass 

        await browser.close()

    # 🔴 LIVE UPDATE 6
    await status_message.edit(content=f"📊 **Step 6/6:** Extraction complete! Saving **{len(data['name of the product'])}** items to an Excel file...")

    # Save to Excel
    if len(data["name of the product"]) > 0:
        filename_safe_query = search_query.replace(" ", "_")
        output_filename = f"{filename_safe_query}_output.xlsx"
        
        df = pd.DataFrame(data)
        df.to_excel(output_filename, index=False)
        return output_filename
    else:
        return None

# --- 2. THE DISCORD COG ---
class AmazonScraperCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="scrape", description="Scrapes Amazon for any product you type!")
    async def scrape(self, interaction: discord.Interaction, search_query: str):
        await interaction.response.defer()
        
        status_message = await interaction.followup.send(f"🕵️‍♂️ Initializing sequence for: **{search_query}**...")
        
        filename = await scrape_amazon(search_query, status_message)
        
        if filename:
            excel_file = discord.File(filename)
            await status_message.edit(content=f"✅ **SUCCESS!** Finished scraping **{search_query}**. Here is your file:")
            await interaction.followup.send(file=excel_file)
        else:
            await status_message.edit(content="❌ **Error:** Could not find any data or the scraper failed.")

# --- 3. THE BOT ENGINE ---
class AutomationBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=intents)

    async def setup_hook(self):
        await self.add_cog(AmazonScraperCog(self))
        await self.tree.sync()
        print("✅ Cog attached and slash commands synced!")

    async def on_ready(self):
        print(f"🟢 Logged in as {self.user}")

bot = AutomationBot()

if __name__ == "__main__":
    bot.run(token)