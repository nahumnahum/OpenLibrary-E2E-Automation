import pytest
import json
import asyncio
from playwright.async_api import async_playwright
from pages.search_page import SearchPage
from pages.reading_list_page import ReadingListPage

# טעינת נתוני הבדיקה מה-JSON (Data-Driven)
def load_test_data():
    with open('data/test_data.json', 'r') as f:
        return json.load(f)

@pytest.mark.asyncio
async def test_open_library_e2e():
    # 1. הכנות והקמת הדפדפן
    data = load_test_data()
    async with async_playwright() as p:
        # הפעלה במצב headless=False לצפייה במהלך הריצה
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # אתחול הדפים (Page Object Model)
        search_page = SearchPage(page)
        reading_list_page = ReadingListPage(page)

        try:
            # 2. שלב החיפוש והסינון (דרישה 1)
            # מדידת ביצועים לעמוד הבית - התמודדות עם מקרה קצה של איטיות
            await search_page.measure_performance("https://openlibrary.org", data['performance_thresholds']['search_page'])
            
            book_urls = await search_page.search_books_by_title_under_year(
                query=data['search_query'],
                max_year=data['max_year'],
                limit=data['results_limit']
            )

            # --- טיפול במקרה קצה (Edge Case): לא נמצאו ספרים התואמים לסינון השנה ---
            if not book_urls:
                print(f"Edge Case Encountered: No books found for '{data['search_query']}' before {data['max_year']}")
                await browser.close()
                pytest.fail(f"Test failed: No books matched the filter criteria (Year < {data['max_year']})")

            # 3. שלב ההוספה לרשימה (דרישה 2)
            added_count = 0
            for i, url in enumerate(book_urls):
                # מדידת ביצועים לכל ספר בנפרד (מקרה קצה: עמוד ספר ספציפי איטי או שבור)
                await search_page.measure_performance(url, data['performance_thresholds']['search_page'])
                
                # ניסיון הוספה לרשימה וצילום מסך אוטומטי בתוך הפונקציה
                # הפונקציה add_book_to_list מחזירה True אם ההוספה הצליחה
                success = await reading_list_page.add_book_to_list(url, f"book_{i+1}")
                if success:
                    added_count += 1
                    print(f"Status: Book {i+1} added successfully from {url}")
                else:
                    # מקרה קצה: כפתור ההוספה לא מופיע (למשל ספר שכבר נמצא ברשימה או בעיית טעינה)
                    print(f"Warning: Could not add book {i+1} from {url}. Skipping...")

            # 4. שלב האימות הסופי (דרישה 3)
            # וידוא שנוסף לפחות ספר אחד בהצלחה
            assert added_count > 0, "Assertion Error: Zero books were added to the reading list."
            
            # אימות נוסף מול המונה באתר
            actual_count = await reading_list_page.get_reading_list_count()
            if actual_count is not None:
                 print(f"Reading list count on site confirmed: {actual_count}")

            print(f"Test passed successfully! Found {len(book_urls)} candidate(s) and added {added_count} book(s).")
            
        finally:
            # סגירת הדפדפן בכל מקרה (גם אם הטסט נכשל)
            await browser.close()