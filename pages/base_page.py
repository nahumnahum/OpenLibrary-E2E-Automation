import json
import os
import time
from playwright.async_api import Page

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    async def measure_performance(self, url: str, threshold_ms: int) -> dict:
        """מדידת ביצועים והפקת דוח JSON"""
        await self.page.goto(url, wait_until="domcontentloaded")
        
        metrics = await self.page.evaluate("""() => {
            const t = window.performance.timing;
            return {
                dom_content_loaded_ms: t.domContentLoadedEventEnd - t.navigationStart,
                load_time_ms: t.loadEventEnd > 0 ? (t.loadEventEnd - t.navigationStart) : (Date.now() - t.navigationStart)
            };
        }""")

        # הדפסה לטרמינל
        print(f"\n[Performance] {url}: {metrics['load_time_ms']}ms")

        # שמירה כ-JSON
        report_data = {
            "url": url,
            "metrics": metrics,
            "threshold_ms": threshold_ms,
            "passed": metrics['load_time_ms'] <= threshold_ms,
            "timestamp": time.time()
        }
        
        # כתיבה לקובץ performance_report.json
        with open("performance_report.json", "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=4)

        return metrics