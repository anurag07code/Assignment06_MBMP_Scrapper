# Minnesota Board of Medical Practice Scraper

This project is a Python-based web automation tool designed to scrape doctor profiles from the Minnesota Board of Medical Practice (BMP) website. It uses Playwright for browser automation and Pandas for data organization.

## 📂 Project Structure
- `main.py`: The central control panel with a menu to run different scraper versions.
- `scraper_clean_single.py`: Scrapes the first doctor and extracts specific fields (Name, License, etc.).
- `scraper_clean_multi.py`: Scrapes 50 doctors and extracts specific formatted fields.
- `scraper_raw_single.py`: Scrapes the first doctor and saves the entire profile text as one block.
- `scraper_raw_multi.py`: Scrapes 10 doctors and saves their entire profile text.
- `requirements.txt`: List of necessary Python libraries.
- `browser_session/`: A directory created during runtime to store browser cookies and cache.

## 🚀 Installation & Setup
1. **Clone the repository**
   - Open your terminal/command prompt and navigate to your project folder.
2. **Create a Virtual Environment (Recommended)**
   ```bash
   # Create the environment
   python -m venv venv
   
   # Activate it (Windows)
   venv\Scripts\activate
   
   # Activate it (Mac/Linux)
   source venv/bin/activate
   ```
3. **Install Requirements**
   ```bash
   pip install -r requirements.txt
   ```
4. **Install Playwright Browsers**
Playwright requires its own browser binaries to run. Install them with this command:
   ```bash
   playwright install chromium
   ```
   or
    ```bash
    playwright install
    ```

## 🛠 Usage
To run the scraper, execute the main entry point:
```bash
python main.py
```
You will be presented with a menu:
- Scrape 1 Doctor (Clean CSV)
- Scrape 1 Doctor (Raw Text CSV)
- Scrape 10 Doctors (Raw Text CSV)
- Scrape 50 Doctors (Clean CSV)

## 🛡 CAPTCHA & Anti-Bot Strategy
This scraper uses a Hybrid Human-in-the-Loop strategy to bypass security measures:
1. **Initial Manual Bypass**
    - When the script starts, it navigates to the search page and pauses.
    - The terminal will display: *Solve any CAPTCHAs in the browser.* Press Enter here when the search page is fully visible.
    - This allows a human to solve the initial "I am not a robot" check or Cloudflare challenge manually.
t2. **Session Persistence (Bypassing CAPTCHA in Loops)**
t    - When multiple doctors are selected (e.g., the 10-doctor or 50-doctor modes), the scraper uses `launch_persistent_context`.
t    - The advantage: Once you solve the CAPTCHA for the first doctor, the "Success Token" (cookie) is saved in the `browser_session` folder.
t    - The bypass: Because the session is saved, subsequent doctors are viewed as being by an "authorized human," usually preventing reCAPTCHA prompts during that session.
t3. **Stealth Settings**
t    - The code includes several parameters to mimic human behavior and avoid triggering security:
delay=500ms: Slows down every click and type action by 0.5 seconds.
disable-blink-features=AutomationControlled: Hides browser automation flags.
vieport: Sets a standard desktop screen resolution.

## 📊 Output
All data is saved in `.csv` format within the root directory (e.g., `first_50_doctors.csv`). These files can be opened in Excel or Google Sheets.

## 📝 Requirements
- Python 3.8+
- Playwright
- Pandas.