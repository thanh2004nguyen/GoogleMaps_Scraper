#!/usr/bin/env python3
"""
Google Maps Bar Scraper - Simplified Version
Scrapes bar information from Google Maps and saves as JSON
"""

import asyncio
import json
import os
import time
from datetime import datetime
from typing import List, Dict
from playwright.async_api import async_playwright

class GoogleMapsScraper:
    def __init__(self):
        self.search_query = "bars in Vietnam"
        self.max_results = 5  # Set to 5 to scrape 5 bars
        self.output_dir = "output"
        
        # Create directories
        os.makedirs(self.output_dir, exist_ok=True)
    
    async def scrape_bars(self) -> List[Dict]:
        """Main scraping function"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            page = await browser.new_page()
            
            try:
                print(f"🔍 Starting search: \"{self.search_query}\"")
                print("📊 Loading results...\n")
                
                # Navigate to Google Maps
                await page.goto('https://www.google.com/maps')
                await page.wait_for_load_state('networkidle')
                
                # Search for bars
                search_box = await page.wait_for_selector('input[name="q"]')
                await search_box.fill(self.search_query)
                await page.press('input[name="q"]', 'Enter')
                await page.wait_for_load_state('networkidle')
                
                # Scroll to load more results
                await self._scroll_to_load_results(page)
                
                # Extract bar listings
                bars = await self._extract_bar_listings(page)
                
                print(f"✅ Found {len(bars)} bars\n")
                
                # Process each bar
                for i, bar_data in enumerate(bars, 1):
                    print(f"#{i}")
                    await self._process_bar_details(page, bar_data, i)
                    print("-" * 60)
                
                await browser.close()
                return bars
                
            except Exception as e:
                print(f"❌ Error during scraping: {e}")
                await browser.close()
                return []
    
    async def _scroll_to_load_results(self, page):
        """Scroll to load more search results"""
        for i in range(5):
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)

    async def _extract_bar_listings(self, page) -> List[Dict]:
        """Extract basic bar information from search results"""
        bars = []
        
        # Wait for results to load
        await page.wait_for_selector('.Nv2PK.THOPZb.CpccDe', timeout=3000)
        
        # Get all bar elements
        result_elements = await page.query_selector_all('.Nv2PK.THOPZb.CpccDe')
        
        for element in result_elements:
            try:
                # 1. Extract name
                name_element = await element.query_selector('.qBF1Pd')
                name = await name_element.text_content() if name_element else "Unknown"
                
                # 2. Extract rating
                rating_element = await element.query_selector('.MW4etd')
                rating = await rating_element.text_content() if rating_element else "0"
                
                # 3. Extract review_count
                review_element = await element.query_selector('.UY7F9')
                review_count = await review_element.text_content() if review_element else "0"
                if review_count and review_count.startswith('(') and review_count.endswith(')'):
                    review_count = review_count[1:-1]
                
                # 4. Extract detail_url
                link_element = await element.query_selector('a[href*="/maps/place/"]')
                detail_url = await link_element.get_attribute('href') if link_element else ""
                
                bars.append({
                    'BarName': name,
                    'BarRating': rating,
                    'BarReviewCount': review_count,
                    'BarDetailUrl': detail_url,
                    'BarAddress': "",
                    'BarPhone': "",
                    'Hours': {
                "Monday": "Closed",
                "Tuesday": "Closed",
                "Wednesday": "Closed",
                "Thursday": "Closed",
                "Friday": "Closed",
                "Saturday": "Closed",
                "Sunday": "Closed"
            },
                    'BarMenuPhotoUrls': []
                })
                
            except Exception as e:
                print(f"⚠️ Error extracting bar listing: {e}")
                continue
        
        return bars

    async def _process_bar_details(self, page, bar_data: Dict, index: int):
        """Process detailed information for a single bar"""
        try:
            # Click on bar to get details
            result_elements = await page.query_selector_all('.Nv2PK.THOPZb.CpccDe')
            if index <= len(result_elements):
                await result_elements[index - 1].click()
                await page.wait_for_timeout(1000)  # Reduced from 2000ms
            
            # 5. Extract BarAddress
            bar_data['BarAddress'] = await self._extract_address(page)
            
            # 6. Extract Phone
            bar_data['BarPhone'] = await self._extract_phone(page)
            
            # 7. Extract Hours
            bar_data['Hours'] = await self._extract_hours(page)
            
            # 8. Extract MenuPhotoFilePaths
            bar_data['BarMenuPhotoUrls'] = await self._extract_menu_images(page)
            
            # Display results
            self._display_bar_info(bar_data)
            
        except Exception as e:
            print(f"❌ Error processing bar {index}: {e}")

    async def _extract_address(self, page) -> str:
        """Extract address"""
        try:
            address_selectors = [
                'div.Io6YTe.fontBodyMedium.kR99db.fdkmkc',
                'div[class*="Io6YTe"]',
                'button[data-item-id="address"] div.Io6YTe',
                'div[aria-label*="Address"] div.Io6YTe'
            ]
            
            for selector in address_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        address = await element.text_content()
                        if address:
                            # Clean up address - remove special characters and extra spaces
                            address = address.strip()
                            # Remove common special characters that might appear
                            address = address.replace('', '').replace('', '').replace('', '')
                            # Remove any other non-printable characters
                            address = ''.join(char for char in address if char.isprintable() or char.isspace())
                            # Clean up extra spaces
                            address = ' '.join(address.split())
                            
                            if address:
                                return address
                except:
                    continue
            
            return ""
            
        except Exception as e:
            return ""

    async def _extract_phone(self, page) -> str:
        """Extract phone number"""
        try:
            phone_selectors = [
                'div.Io6YTe.fontBodyMedium.kR99db.fdkmkc',
                'div[class*="Io6YTe"]',
                'button[data-item-id*="phone"] div.Io6YTe',
                'div[aria-label*="Phone"] div.Io6YTe'
            ]
            
            for selector in phone_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        phone = await element.text_content()
                        if phone and ('+' in phone or phone.replace(' ', '').isdigit()):
                            phone = phone.strip()
                            return phone
                except:
                    continue
            
            return ""
            
        except Exception as e:
            return ""

    async def _extract_hours(self, page) -> Dict:
        """Extract operating hours"""
        try:
            hours = {
                "Monday": "Closed", "Tuesday": "Closed", "Wednesday": "Closed",
                "Thursday": "Closed", "Friday": "Closed", "Saturday": "Closed", "Sunday": "Closed"
            }
            await page.wait_for_timeout(500)  # Reduced from 2000ms
            
            # Case 1: Check if hours table is already visible (expanded)
            hours_table = await page.query_selector('table.eK4R0e.fontBodyMedium')
            if hours_table:
                rows = await hours_table.query_selector_all('tr')
                hours_data = {}
                
                for row in rows:
                    try:
                        day_cell = await row.query_selector('td:first-child div')
                        if day_cell:
                            day_text = await day_cell.text_content()
                            day_text = day_text.strip() if day_text else ""
                            
                            hours_cell = await row.query_selector('td:nth-child(2) li')
                            if hours_cell:
                                hours_text = await hours_cell.text_content()
                                hours_text = hours_text.strip() if hours_text else ""
                                
                                if day_text and hours_text:
                                    hours_data[day_text] = hours_text
                    except Exception as e:
                        continue
                
                if hours_data:
                    parsed_hours = self._parse_table_hours(hours_data)
                    return parsed_hours
            
            # Case 2: Hours table not visible, need to click "See more hours" button
            see_more_hours_selectors = [
                'span.HlvSq', 'span:has-text("See more hours")', 'button:has-text("See more hours")',
                'button[aria-label*="See more hours"]', 'button[aria-label*="See more"]',
                'div:has-text("See more hours")'
            ]
            
            hours_button = None
            for selector in see_more_hours_selectors:
                try:
                    hours_button = await page.query_selector(selector)
                    if hours_button:
                        break
                except:
                    continue
            
            if not hours_button:
                alt_selectors = [
                    'button.CsEnBe', 'button[data-item-id="oh"]', 'div.RcCsl button'
                ]
                for selector in alt_selectors:
                    try:
                        hours_button = await page.query_selector(selector)
                        if hours_button:
                            break
                    except:
                        continue
            
            if hours_button:
                await hours_button.click()
                await page.wait_for_timeout(1000)  # Reduced from 3000ms
                
                hours_table = await page.query_selector('table.eK4R0e.fontBodyMedium')
                if hours_table:
                    rows = await hours_table.query_selector_all('tr')
                    hours_data = {}
                    
                    for row in rows:
                        try:
                            day_cell = await row.query_selector('td:first-child div')
                            if day_cell:
                                day_text = await day_cell.text_content()
                                day_text = day_text.strip() if day_text else ""
                                
                                hours_cell = await row.query_selector('td:nth-child(2) li')
                                if hours_cell:
                                    hours_text = await hours_cell.text_content()
                                    hours_text = hours_text.strip() if hours_text else ""
                                    
                                    if day_text and hours_text:
                                        hours_data[day_text] = hours_text
                        except Exception as e:
                            continue
                    
                    if hours_data:
                        parsed_hours = self._parse_table_hours(hours_data)
                        
                        # Try to click back button (only for Case 2) - with shorter timeout
                        back_button = await page.query_selector('span.google-symbols.G47vBd[aria-hidden="true"]')
                        if back_button:
                            try:
                                # Set a shorter timeout for the click operation
                                await back_button.click(timeout=1000)  # 1 second timeout
                                await page.wait_for_timeout(500)  # Reduced from 1000ms
                            except Exception as e:
                                # Continue anyway since we already got the hours data
                                # Try to navigate back to overview by clicking on the bar again
                                try:
                                    result_elements = await page.query_selector_all('.Nv2PK.THOPZb.CpccDe')
                                    if len(result_elements) > 0:
                                        await result_elements[0].click()
                                        await page.wait_for_timeout(1000)  # Reduced from 2000ms
                                except:
                                    pass
                        
                        return parsed_hours
            
            return hours
            
        except Exception as e:
            return {
                "Monday": "Closed", "Tuesday": "Closed", "Wednesday": "Closed",
                "Thursday": "Closed", "Friday": "Closed", "Saturday": "Closed", "Sunday": "Closed"
            }

    def _parse_table_hours(self, hours_data: Dict[str, str]) -> Dict[str, str]:
        """Parse hours from table data"""
        parsed_hours = {
            "Monday": "Closed",
            "Tuesday": "Closed",
            "Wednesday": "Closed",
            "Thursday": "Closed",
            "Friday": "Closed",
            "Saturday": "Closed",
            "Sunday": "Closed"
        }
        
        day_mapping = {
            'monday': 'Monday',
            'tuesday': 'Tuesday', 
            'wednesday': 'Wednesday',
            'thursday': 'Thursday',
            'friday': 'Friday',
            'saturday': 'Saturday',
            'sunday': 'Sunday'
        }
        
        for day_text, hours_text in hours_data.items():
            day_lower = day_text.lower()
            if day_lower in day_mapping:
                parsed_hours[day_mapping[day_lower]] = hours_text
        
        return parsed_hours

    async def _extract_menu_images(self, page) -> List[str]:
        """Extract menu images from Menu tab"""
        try:
            # Wait a bit for page to stabilize
            await page.wait_for_timeout(500)  # Reduced from 2000ms
            
            # Step 1: Click on Menu tab
            menu_tab_selectors = [
                '//div[contains(text(), "Menu")]',
                '//span[contains(text(), "Menu")]',
                'button[aria-label*="Menu"]',
                'div[role="tab"]:has-text("Menu")',
                'button:has-text("Menu")'
            ]
            
            menu_tab = None
            for selector in menu_tab_selectors:
                try:
                    menu_tab = await page.query_selector(selector)
                    if menu_tab:
                        break
                except:
                    continue
            
            if not menu_tab:
                # Try to navigate back to overview
                try:
                    result_elements = await page.query_selector_all('.Nv2PK.THOPZb.CpccDe')
                    if len(result_elements) > 0:
                        await result_elements[0].click()
                        await page.wait_for_timeout(1000)  # Reduced from 2000ms
                        
                        # Try to find menu tab again
                        for selector in menu_tab_selectors:
                            try:
                                menu_tab = await page.query_selector(selector)
                                if menu_tab:
                                    break
                            except:
                                continue
                except Exception as e:
                    pass
            
            if not menu_tab:
                return []
            
            # Step 2: Click on Menu tab
            await menu_tab.click()
            await page.wait_for_timeout(1500)  # Reduced from 3000ms
            
            # Step 3: Find menu carousel
            menu_section = await page.query_selector('div[aria-label="Menu"]')
            if not menu_section:
                return []
            
            # Step 4: Find the carousel container
            dryry_container = await menu_section.query_selector('.dryRY')
            if not dryry_container:
                return []
            
            # Step 5: Get initial images
            ofkbgf_containers = await dryry_container.query_selector_all('.ofKBgf')
            menu_images = []
            
            for container in ofkbgf_containers:
                images = await container.query_selector_all('img.DaSXdd')
                for img in images:
                    src = await img.get_attribute('src')
                    if src and 'googleusercontent.com' in src:
                        menu_images.append(src)
            
            # Step 6: Hover and click next to get more images (reduced to 2 clicks)
            try:
                await dryry_container.hover()
                await page.wait_for_timeout(500)  # Reduced from 1000ms
                
                next_button = await menu_section.query_selector('button[jsaction*="next"]')
                if next_button:
                    for i in range(2):  # Reduced from 3 to 2 clicks
                        try:
                            await next_button.click()
                            await page.wait_for_timeout(500)  # Reduced from 1000ms
                            
                            # Get new images after clicking
                            new_containers = await dryry_container.query_selector_all('.ofKBgf')
                            
                            for container in new_containers:
                                images = await container.query_selector_all('img.DaSXdd')
                                for img in images:
                                    src = await img.get_attribute('src')
                                    if src and 'googleusercontent.com' in src and src not in menu_images:
                                        menu_images.append(src)
                        except Exception as click_error:
                            break
            except Exception as e:
                pass
            
            # Remove duplicates and return
            unique_images = list(set(menu_images))
            return unique_images
            
        except Exception as e:
            return []
    
    def _display_bar_info(self, bar_data: Dict):
        """Display bar information in a beautiful format"""
        print(f"  📍 Name         : {bar_data['BarName']}")
        print(f"  🌟 Rating       : {bar_data['BarRating']}")
        print(f"  💬 Reviews      : {bar_data['BarReviewCount']}")
        print(f"  🖼️ Images       : {len(bar_data['BarMenuPhotoUrls'])}")
        print(f"  📍 Address      : {bar_data.get('BarAddress', 'N/A')}")
        print(f"  📞 Phone        : {bar_data.get('BarPhone', 'N/A')}")
        print(f"  🔗 URL          : {bar_data.get('BarDetailUrl', 'N/A')}")
        
        # Display hours in a beautiful format
        hours = bar_data.get('Hours', {})
        if hours:
            print(f"  ⏰ Opening Hours:")
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            for day in days:
                hours_text = hours.get(day, "Closed")
                print(f"    - {day:<12} : {hours_text}")
        else:
            print(f"  ⏰ Opening Hours: Not available")

    def save_json(self, data: List[Dict]):
        """Save data to JSON file"""
        current_date = datetime.now().strftime("%Y%m%d")
        output_file = os.path.join(self.output_dir, f"{self.search_query}_{current_date}.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n💾 JSON data saved to {output_file}")

async def main():
    scraper = GoogleMapsScraper()
    bars = await scraper.scrape_bars()
    
    if bars:
        scraper.save_json(bars)
        print(f"\n🎉 Scraping completed!")
        print(f"📊 Total bars scraped: {len(bars)}")
    else:
        print("❌ No bars were scraped")

if __name__ == "__main__":
    asyncio.run(main()) 