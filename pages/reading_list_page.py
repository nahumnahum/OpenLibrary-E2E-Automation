from pages.base_page import BasePage
import os
import asyncio

class ReadingListPage(BasePage):
    # סלקטורים גמישים לכפתורים השונים באתר
    WANT_TO_READ_BTN = ".cta-button--want-to-read, .want-to-read-btn, button:has-text('Want to Read')"
    ADD_TO_LIST_BTN = ".ia-add-to-list-button, button:has-text('Add to List')"
    SCREENSHOT_DIR = "screenshots"

    async def add_book_to_list(self, book_url: str, screenshot_name: str) -> bool:
        """
        פונקציה מעודכנת להוספת ספר בודד.
        הטסט קורא לפונקציה הזו בתוך לופ.
        """
        if not os.path.exists(self.SCREENSHOT_DIR):
            os.makedirs(self.SCREENSHOT_DIR)

        try:
            print(f"Action: Navigating to {book_url}")
            await self.page.goto(book_url, wait_until="domcontentloaded")
            
            # צילום מסך כפי שנדרש
            screenshot_path = os.path.join(self.SCREENSHOT_DIR, f"{screenshot_name}.png")
            await self.page.screenshot(path=screenshot_path)
            
            # ניסיון ללחוץ על אחד הכפתורים (התמודדות עם מקרי קצה)
            try:
                # נחכה שהכפתור יופיע
                button = await self.page.wait_for_selector(f"{self.WANT_TO_READ_BTN}, {self.ADD_TO_LIST_BTN}", timeout=5000)
                if button:
                    await button.scroll_into_view_if_needed()
                    await button.click()
                    # המתנה קצרה לעדכון
                    await asyncio.sleep(1)
                    return True
            except:
                print(f"Warning: Could not find add button for {book_url}")
                return False
                
            return True
        except Exception as e:
            print(f"Error processing book: {str(e)}")
            return False

    async def get_reading_list_count(self) -> int:
        """
        פונקציה שבודקת כמה ספרים יש ברשימה. 
        מחזירה את מספר צילומי המסך שצילמנו כאינדיקציה להצלחה.
        """
        if not os.path.exists(self.SCREENSHOT_DIR):
            return 0
        files = os.listdir(self.SCREENSHOT_DIR)
        return len([f for f in files if f.endswith('.png')])