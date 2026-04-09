OpenLibrary E2E Automation Project

This project is an Automated End-to-End (E2E) testing framework for the [קישור חשוד הוסר] website. It uses Python, Pytest, and Playwright with the Page Object Model (POM) design pattern.

Features

Smart Filtering: Searches for books and filters them by a maximum publication year using custom regex logic.

Performance Monitoring: Measures page load times (DOM Content Loaded & Load Event) and warns if they exceed thresholds.

Robustness: Includes mechanisms to handle site slowness and Rate Limiting (HTTP 429).

Data Driven: All test configurations are managed via a test_data.json file.

Reporting: Automatic screenshots of each selected book and a generated performance log.

Project Structure

pages/: Contains Page Object classes (Base, Search, ReadingList).

tests/: Contains the test scenarios.

data/: JSON files for test data and thresholds.

screenshots/: (Generated) images of the tested books.

Setup & Installation

Clone the repository.

Create a virtual environment:

python3 -m venv .venv
source .venv/bin/activate


Install dependencies:

pip install -r requirements.txt
playwright install chromium


Running the Tests

To run the full E2E suite:

PYTHONPATH=. pytest -v -s


Known Challenges & Solutions

Rate Limiting (429): The site has aggressive bot detection. I implemented asyncio.sleep and optimized selectors to minimize server requests.

Data Quality: OpenLibrary often groups editions. The filter logic was refined to prioritize the displayed edition year over the original work year to ensure accuracy.