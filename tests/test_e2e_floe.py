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
        # הפעלה במצב headless=False כדי שתוכל לראות את זה רץ (במבחן אמיתי אפשר True)
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # אתחול הדפים (POM)
        search_page = SearchPage(page)
        reading_list_page = ReadingListPage(page)

        # 2. שלב החיפוש והסינון (דרישה 1)
        # נבצע גם מדידת ביצועים על הדרך
        await search_page.measure_performance("https://openlibrary.org", data['performance_thresholds']['search_page'])
        
        book_urls = await search_page.search_books_by_title_under_year(
            query=data['search_query'],
            max_year=data['max_year'],
            limit=data['results_limit']
        )

        # וידוא שנמצאו ספרים
        assert len(book_urls) > 0, "No books were found matching the criteria!"

        # 3. שלב ההוספה לרשימה (דרישה 2)
        await reading_list_page.add_books_to_reading_list(book_urls)

        # 4. שלב האימות הסופי (דרישה 3)
        actual_count = await reading_list_page.get_reading_list_count()
        
        # אימות (Assertion)
        assert actual_count >= len(book_urls), f"Expected at least {len(book_urls)} books, but found {actual_count}"

        print(f"Test passed successfully! Found and added {len(book_urls)} books.")
        await browser.close()