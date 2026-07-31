from playwright.sync_api import sync_playwright, expect
import os

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Navigate to the frontend (using the static server port)
        page.goto("http://localhost:8081")

        # Verify initial state
        try:
            expect(page.get_by_role("heading", name="Feature Extraction Engine")).to_be_visible(timeout=5000)
            print("Heading found.")
        except Exception as e:
            print(f"Heading not found: {e}")
            print(page.content()) # Print content for debugging
            browser.close()
            return

        # Wait for input
        page.locator('input[type="file"]').wait_for(state="attached")

        # Upload a file
        file_path = os.path.abspath("demo1.jpg")
        page.set_input_files('input[type="file"]', file_path)

        expect(page.get_by_role("button", name="extract features ✨")).to_be_visible()
        # Click upload button
        page.get_by_role("button", name="extract features ✨").click()

        # Wait for results
        try:
            expect(page.get_by_text("Original Input")).to_be_visible(timeout=30000)
            expect(page.get_by_text("Edge Map")).to_be_visible()
            expect(page.get_by_text("Contour Overlay")).to_be_visible()
            print("Results found.")
        except Exception as e:
             print(f"Results not found: {e}")
             print(page.content())

        # Take screenshot
        page.screenshot(path="verification/verification.png")
        print("Screenshot saved to verification/verification.png")

        browser.close()

if __name__ == "__main__":
    run()
