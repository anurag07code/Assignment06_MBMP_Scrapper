from playwright.sync_api import sync_playwright
import time
import pandas as pd
import os
import shutil

def scrape_first_doctor_profile():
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
            # Wait for table to load
            page.wait_for_selector(".p-datatable", timeout=30000)
            page.wait_for_timeout(3000)

            # DEFINE rows 
            rows = page.locator(".p-datatable-tbody tr")

            if rows.count() == 0:
                raise Exception("No rows found")


            # Click first row
            first_row = rows.first

            # Extract name BEFORE click
            doctor_name = first_row.locator("td").first.inner_text()

            print(f"Opening profile for: {doctor_name}")

            first_row.scroll_into_view_if_needed()
            first_row.click()


            page.wait_for_selector("text=PROFILE", timeout=15000)
            page.wait_for_timeout(2000)
            # Define expanded container
            expanded = page.locator("div:has-text('PROFILE')").first

            # Helper function to extract field safely
            def get_field(label):
                try:
                    return expanded.locator(f"text={label}").locator("..").inner_text().split("\n")[-1]
                except:
                    return "N/A"

            # Extract data
            doctor_details = {
                "Full Name": get_field("Name"),
                "Birth Year": get_field("Birth Year"),
                "Gender": get_field("Gender"),
                "Address": get_field("Designated Address"),

                "Credential Type": get_field("Type"),
                "License Number": get_field("Number"),
                "Issue Date": get_field("Issue Date"),
                "Expire Date": get_field("Expire Date"),

                "Medical School": get_field("School"),
                "Degree": get_field("Degree"),
                "Location": get_field("Location")
            }

           
            # 8. Save and Close
            df = pd.DataFrame([doctor_details])
            output_file = "first_doctor_profile.csv"
            df.to_csv(output_file, index=False)
            print(f"\n✅ Successfully scraped data for {doctor_name}")
            print(f"Data saved to {output_file}")

        except Exception as e:
            print(f"❌ An error occurred: {e}")
            page.screenshot(path="error_debug.png")
            print("Saved error_debug.png for troubleshooting.")

        finally:
            context.close()

def scrape_first_doctor_raw_profile():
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
            # Wait for table to load
            page.wait_for_selector(".p-datatable", timeout=30000)
            page.wait_for_timeout(3000)

            all_doctors = []

            # DEFINE rows 
            rows = page.locator(".p-datatable-tbody tr")

            if rows.count() == 0:
                raise Exception("No rows found")


            # Click first row
            row = rows.first

            # Extract name BEFORE click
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
            output_file = "firstraw_doctors.csv"
            df.to_csv(output_file, index=False)

            print(f"\n✅ Successfully scraped {len(all_doctors)} doctors")
            print(f"Data saved to {output_file}")

        except Exception as e:
            print(f"❌ An error occurred: {e}")
            page.screenshot(path="error_debug.png")
            print("Saved error_debug.png for troubleshooting.")

        finally:
            context.close()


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


def scrape_doctors_profile():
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

            count = min(50, rows.count())  # first 50 doctors

            all_doctors = []

            for i in range(50):
                print(f"\n🔎 Processing doctor {i+1}")

                # 🔥 RE-GET rows every time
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

                '''def get_field(label):
                    try:
                        return expanded.locator(f"text={label}").locator("..").inner_text().split("\n")[-1]
                    except:
                        return "N/A"'''
                
                def extract_value(text, label):
                    try:
                        parts = text.split(label)
                        if len(parts) > 1:
                            return parts[1].split("\n")[1].strip()
                        return "N/A"
                    except:
                        return "N/A"

                text = expanded.inner_text()
                try:
                    name = expanded.locator("text=Name").first.locator("xpath=following::div[1]").inner_text().strip()
                except:
                    name = doctor_name  # fallback

                try:
                    birth_year = expanded.locator("text=Birth Year").first.locator("xpath=following::div[1]").inner_text().strip()
                except:
                    birth_year = "N/A"

                doctor_details = {
                    "Name": name,
                    "Birth Year": birth_year,
                    "Gender": extract_value(text, "Gender"),
                    "Address": extract_value(text, "Designated Address"),
                    "Email": extract_value(text, "Email"),

                    "Credential Status": extract_value(text, "Cancelled Inactive"),
                    "Credential Type": extract_value(text, "Type"),
                    "License Number": extract_value(text, "Number"),
                    "Credential Issue Date": extract_value(text, "Issue Date"),
                    "Credential Expiry Date": extract_value(text, "Expire Date"),

                    "Medical School": extract_value(text, "School"),
                    "Degree": extract_value(text, "Degree"),
                    "Education Location": extract_value(text, "Location"),
                    "Education Issue Date": extract_value(text, "Issue Date"),

                    "Public Actions": extract_value(text, "Public Actions"),
                    "Practice Location": extract_value(text, "Practice Location"),
                    "Specialty": extract_value(text, "Area of Specialty"),
                    "Criminal Convictions": extract_value(text, "Criminal Convictions"),

                    "Last Updated": extract_value(text, "This information is valid as of")
                }

     

                '''doctor_details = {
                    "Full Name": get_field("Name"),
                    "Birth Year": get_field("Birth Year"),
                    "Gender": get_field("Gender"),
                    "Address": get_field("Designated Address"),

                    "Credential Type": get_field("Type"),
                    "License Number": get_field("Number"),
                    "Issue Date": get_field("Issue Date"),
                    "Expire Date": get_field("Expire Date"),

                    "Medical School": get_field("School"),
                    "Degree": get_field("Degree"),
                    "Location": get_field("Location")
                }'''

                all_doctors.append(doctor_details)

                row.click()  # collapse back

                page.wait_for_timeout(1000)

            

            df = pd.DataFrame(all_doctors)
            output_file = "first_50_doctors.csv"
            df.to_csv(output_file, index=False)

            print(f"\n✅ Successfully scraped {len(all_doctors)} doctors")
            print(f"Data saved to {output_file}")


        except Exception as e:
            print(f"❌ An error occurred: {e}")
            page.screenshot(path="error_debug.png")
            print("Saved error_debug.png for troubleshooting.")

        finally:
            context.close()




if __name__ == "__main__":
    scrape_first_doctor_profile()
    #scrape_first_doctor_raw_profile()
    #scrape_doctors_raw_profile()
    #scrape_doctors_profile()