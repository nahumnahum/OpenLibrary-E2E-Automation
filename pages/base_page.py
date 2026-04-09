import time
from playwright.async_api import Page

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    async def measure_performance(self, url: str, threshold_ms: int) -> dict:
        """מדידת ביצועי טעינת עמוד והדפסה לטרמינל ולדו"ח"""
        start_time = time.time()
        
        # ניווט והמתנה לטעינה בסיסית
        await self.page.goto(url, wait_until="domcontentloaded")
        
        # שליפת מדדי ביצועים פנימיים מהדפדפן
        metrics = await self.page.evaluate("""() => {
            const t = window.performance.timing;
            return {
                dom_content_loaded_ms: t.domContentLoadedEventEnd - t.navigationStart,
                load_time_ms: t.loadEventEnd > 0 ? (t.loadEventEnd - t.navigationStart) : (Date.now() - t.navigationStart)
            };
        }""")

        # חישוב זמן טעינה כולל "חי" למקרה שהמדדים מהדפדפן עוד לא התעדכנו
        actual_duration_ms = metrics['load_time_ms']
        
        # הדפסה לטרמינל (כדי שתוכל לראות את זה ב-pytest -s)
        print(f"\n[Performance] URL: {url}")
        print(f"  - Load Time: {actual_duration_ms}ms (Threshold: {threshold_ms}ms)")
        print(f"  - DOM Content Loaded: {metrics['dom_content_loaded_ms']}ms")

        # בדיקת עמידה בסף והדפסת אזהרה
        if actual_duration_ms > threshold_ms:
            print(f"  ⚠️  Warning: Load time exceeded threshold by {actual_duration_ms - threshold_ms}ms!")

        # יצירת דו"ח ביצועים בקובץ טקסט (הדו"ח למשתמש שדיברנו עליו)
        with open("performance_report.txt", "a", encoding="utf-8") as f:
            f.write(f"URL: {url} | Load: {actual_duration_ms}ms | Threshold: {threshold_ms}ms | Status: {'FAIL' if actual_duration_ms > threshold_ms else 'PASS'}\n")

        return metrics