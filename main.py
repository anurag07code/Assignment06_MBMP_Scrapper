from scraper_clean_single import scrape_first_doctor_profile
from scraper_raw_single import scrape_first_doctor_raw_profile
from scraper_raw_multi import scrape_doctors_raw_profile
from scraper_clean_multi import scrape_doctors_profile

def menu():
    print("--- MN Doctor Scraper Menu ---")
    print("1. Scrape 1 Doctor (Clean CSV)")
    print("2. Scrape 1 Doctor (Raw Text CSV)")
    print("3. Scrape 10 Doctors (Raw Text CSV)")
    print("4. Scrape 50 Doctors (Clean CSV)")
    print("5. Exit")
    
    choice = input("Enter your choice (1-5): ")
    
    if choice == '1':
        scrape_first_doctor_profile()
    elif choice == '2':
        scrape_first_doctor_raw_profile()
    elif choice == '3':
        scrape_doctors_raw_profile()
    elif choice == '4':
        scrape_doctors_profile()
    elif choice == '5':
        print("Exiting...")
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    menu()