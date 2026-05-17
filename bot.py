import discord
from discord.ext import commands
import requests
import asyncio
import json
from playwright.async_api import async_playwright
import random
import string

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# === CONFIG ===
RAM_URL = "http://localhost:8080"  # Change to your RAM port
RAM_PASSWORD = "your_strong_password_here"
PROXY_LIST = ["http://proxy1:port", "http://proxy2:port"]  # Add your proxies
TEMP_MAIL_API = "https://api.temp-mail.org"  # Or use your preferred (e.g., Guerrilla, 1secmail, etc.)

def generate_password(length=12):
    return ''.join(random.choices(string.ascii_letters + string.digits + "!@#$%", k=length))

async def create_roblox_account(proxy=None):
    """Automate Roblox signup using Playwright"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy={"server": proxy} if proxy else None)
        context = await browser.new_context()
        page = await context.new_page()
        
        await page.goto("https://www.roblox.com/CreateAccount")
        
        # Fill signup form (adapt selectors if Roblox changes UI)
        username = "AutoUser" + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        email = await get_temp_email()  # Implement below
        
        await page.fill('input[name="username"]', username)  # Update selectors as needed
        await page.fill('input[type="password"]', generate_password())
        # Add birthday, gender, etc. â Roblox flow changes; inspect current page
        
        # Handle CAPTCHA manually or use solver service here (2Captcha, etc.)
        print(f"Created account attempt: {username}")
        
        # After signup success, get .ROBLOSECURITY cookie
        cookies = await context.cookies()
        roblox_cookie = next((c['value'] for c in cookies if c['name'] == '.ROBLOSECURITY'), None)
        
        await browser.close()
        return username, roblox_cookie

async def get_temp_email():
    # Example with a temp mail service - replace with real API call
    return "temp" + ''.join(random.choices(string.digits, k=6)) + "@example.com"

async def import_to_ram(username, cookie):
    """Import fresh cookie into RAM via API"""
    url = f"{RAM_URL}/ImportCookie"
    params = {
        "Cookie": cookie,
        "Password": RAM_PASSWORD
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        print(f"Imported {username} to RAM: {r.text}")
        return r.text
    except Exception as e:
        return f"Error: {e}"

@bot.event
async def on_ready():
    print(f"EDEN-XANDER Bot online as {bot.user}")

@bot.command()
async def createaccounts(ctx, amount: int = 1):
    """!createaccounts 5  â Creates N accounts"""
    await ctx.send(f"Starting creation of **{amount}** Roblox accounts. This may take time...")
    
    for i in range(amount):
        proxy = random.choice(PROXY_LIST) if PROXY_LIST else None
        await ctx.send(f"Creating account {i+1}/{amount} using proxy: {proxy[:20]}...")
        
        username, cookie = await create_roblox_account(proxy)
        if cookie:
            result = await import_to_ram(username, cookie)
            await ctx.send(f"â **{username}** created & imported to RAM.\nResult: {result}")
        else:
            await ctx.send(f"â Failed for account {i+1}")
        
        await asyncio.sleep(random.uniform(30, 90))  # Anti-detection delay

@bot.command()
async def ramstatus(ctx):
    """Check RAM accounts"""
    try:
        r = requests.get(f"{RAM_URL}/GetAccounts?Password={RAM_PASSWORD}")
        await ctx.send(f"RAM Accounts: {r.text}")
    except:
        await ctx.send("Cannot reach RAM WebServer.")

bot.run("YOUR_DISCORD_BOT_TOKEN_HERE")
