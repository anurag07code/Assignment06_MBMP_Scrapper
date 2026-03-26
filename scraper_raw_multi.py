from playwright.sync_api import sync_playwright
import time
import pandas as pd
import os
import shutil

def scrape_doctors_raw_profile():
    with sync_playwright() as p:
        # 1. Setup Session Directory
        user_data_dir = os.path.join(os.getcwd(), "browser_session")
        if os.path.exists(user_data_dir):
            shutil.rmtree(user_data_dir)

        # 2. Launch Browser with Stealth Settings
        context = p.chromium.launch_persistent_context(
            user_data_dir,
            headless=False,
            slow_mo=500,  # Slows down actions to look human
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1366, "height": 950}
        )
        
            

        page = context.pages[0] if context.pages else context.new_page()
        print("Navigating to site...")
        page.goto("https://bmp.hlb.state.mn.us/#/onlineEntitySearch", wait_until="domcontentloaded", timeout=60000)

        try:
            # 3. Handle Initial Security/Load
            print("Solve any CAPTCHAs in the browser. Press Enter here when the search page is fully visible.")
            input()
            
            # 4. Interact with the PrimeNG Dropdown
            # Click the dropdown trigger
            dropdown = page.locator(".p-dropdown-trigger").first
            dropdown.wait_for(state="visible", timeout=10000)
            dropdown.click()
            
            # Wait for the overlay list and click 'Physician and Surgeon'
            page.get_by_role("option", name="Physician and Surgeon", exact=True).click()
            print("Selected: Physician and Surgeon")

            # 5. Click the Search Button
            search_btn = page.get_by_role("button", name="Search")
            search_btn.click()
            print("Search button clicked.")

            # 6. Wait for Results and Select the FIRST Doctor
            # Wait for table
            page.wait_for_selector(".p-datatable", timeout=30000)
            page.wait_for_timeout(3000)

            rows = page.locator(".p-datatable-tbody tr")

            count = min(10, rows.count())  # first 10 doctors

            all_doctors = []

            for i in range(10):
                print(f"\n🔎 Processing doctor {i+1}")

                # RE-GET rows every time
                rows = page.locator(".p-datatable-tbody tr")

                row = rows.nth(i)

                # Extract ONLY visible name (first column)
                doctor_name = row.locator("td").nth(0).inner_text().strip()

                print(f"Opening profile for: {doctor_name}")

                row.scroll_into_view_if_needed()
                row.click()

                # Wait for expansion
                page.wait_for_selector("text=PROFILE", timeout=15000)
                page.wait_for_timeout(1500)

                expanded = page.locator("div:has-text('PROFILE')").first

                 # FULL TEXT
                full_text = expanded.inner_text()

                all_doctors.append({
                    "Doctor Name": doctor_name,
                    "Full Profile": full_text
                })

                row.click()  # collapse back

                page.wait_for_timeout(1000)

            

            df = pd.DataFrame(all_doctors)
            output_file = "first_raw_10_doctors.csv"
            df.to_csv(output_file, index=False)

            print(f"\n✅ Successfully scraped {len(all_doctors)} doctors")
            print(f"Data saved to {output_file}")


        except Exception as e:
            print(f"❌ An error occurred: {e}")
            page.screenshot(path="error_debug.png")
            print("Saved error_debug.png for troubleshooting.")

        finally:
            context.close()