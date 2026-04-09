import re
import asyncio
from pages.base_page import BasePage

class SearchPage(BasePage):
    # סלקטורים יציבים לזיהוי תוצאות ונתוני שנים
    RESULT_ITEMS = ".search-result-item, li.searchResultItem"
    TITLE_LINK = "h3 a"
    YEAR_SELECTORS = ".published, .first-published, .bookEditions"

    async def search_books_by_title_under_year(self, query: str, max_year: int, limit: int = 5) -> list[str]:
        search_url = f"https://openlibrary.org/search?q={query.replace(' ', '+')}"
        print(f"Action: Searching for '{query}' (Target Year < {max_year})")
        
        # ניווט עם המתנה לטעינת התוכן הבסיסי
        await self.page.goto(search_url, wait_until="domcontentloaded")
        
        # השהיה קלה למניעת חסימת 429 (Too Many Requests)
        await asyncio.sleep(2)
        
        try:
            # המתנה להופעת התוצאות (עד 20 שניות בגלל איטיות האתר)
            await self.page.wait_for_selector(self.RESULT_ITEMS, timeout=20000)
        except:
            print("Error: Search results not found or site is blocking requests.")
            return []

        collected_urls = []
        items = await self.page.query_selector_all(self.RESULT_ITEMS)
        
        print(f"Info: Found {len(items)} raw results. Filtering by edition year...")

        for item in items:
            if len(collected_urls) >= limit:
                break

            # 1. חילוץ טקסט השנה מהאלמנטים הרלוונטיים ביותר
            year_text = ""
            year_el = await item.query_selector(self.YEAR_SELECTORS)
            if year_el:
                year_text = await year_el.inner_text()
            
            # 2. גיבוי: חיפוש שנה בטקסט הכללי של הכרטיס עם הקשר (published/edition)
            if not year_text:
                full_text = await item.inner_text()
                match = re.search(r'(?:published|edition|in)\s+(\d{4})', full_text, re.IGNORECASE)
                if match:
                    year_text = match.group(1)

            # 3. מציאת כל המספרים בני 4 ספרות
            years = [int(y) for y in re.findall(r'\d{4}', year_text)]
            
            if years:
                # לוקחים את השנה הגבוהה ביותר (המהדורה) כדי להימנע מסינון שגוי לפי שנת מקור (כמו 1479)
                found_year = max(years)
                
                # ביצוע הסינון לפי דרישות המשימה
                if found_year < max_year:
                    title_el = await item.query_selector(self.TITLE_LINK)
                    if title_el:
                        href = await title_el.get_attribute("href")
                        full_url = f"https://openlibrary.org{href}"
                        
                        if full_url not in collected_urls:
                            collected_urls.append(full_url)
                            print(f"Status: Matched '{await title_el.inner_text()}' (Year: {found_year})")
            else:
                # אם לא נמצאה שנה, נדלג על הספר כדי להבטיח עמידה בדרישות הסינון
                continue

        print(f"Final Status: Collected {len(collected_urls)} books matching criteria.")
        return collected_urls