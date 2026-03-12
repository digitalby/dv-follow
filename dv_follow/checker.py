import time
from datetime import datetime
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from .models import Case, StatusResult

ESC_URL = "https://dvprogram.state.gov/ESC/"


def check_case(case: Case, screenshots_dir: str) -> StatusResult:
    import undetected_chromedriver as uc

    screenshots_path = Path(screenshots_dir)
    screenshots_path.mkdir(parents=True, exist_ok=True)

    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    driver = uc.Chrome(options=options)

    try:
        driver.get(ESC_URL)
        wait = WebDriverWait(driver, 30)

        # Wait for the form to load
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
        time.sleep(2)

        # Fill confirmation number
        conf_input = driver.find_element(By.ID, "ConfirmationNumber")
        conf_input.clear()
        conf_input.send_keys(case.confirmation_number)

        # Fill last name
        name_input = driver.find_element(By.ID, "LastName")
        name_input.clear()
        name_input.send_keys(case.last_name)

        # Fill year of birth (select element)
        yob_select = Select(driver.find_element(By.ID, "YearOfBirth"))
        yob_select.select_by_value(str(case.year_of_birth))

        label = case.label or case.confirmation_number
        print(f"\n[{label}] Form filled. Please solve the CAPTCHA in the browser.")
        input("Press Enter here after solving the CAPTCHA...")

        # Click submit
        submit_btn = driver.find_element(By.ID, "btnSubmit")
        submit_btn.click()

        # Wait for result page
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "entryStatus")))
        time.sleep(2)

        # Capture result
        result_el = driver.find_element(By.CLASS_NAME, "entryStatus")
        status_text = result_el.text.strip()

        # Take screenshot
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_num = case.confirmation_number[-6:]
        screenshot_file = screenshots_path / f"{safe_num}_{ts}.png"
        driver.save_screenshot(str(screenshot_file))

        selected = _is_selected(status_text)

        return StatusResult(
            case=case,
            status_text=status_text,
            selected=selected,
            timestamp=datetime.now(),
            screenshot_path=str(screenshot_file),
        )
    finally:
        driver.quit()


def _is_selected(status_text: str) -> bool:
    text_lower = status_text.lower()
    if "has been selected" in text_lower or "been randomly selected" in text_lower:
        return True
    if "has not been selected" in text_lower or "not been selected" in text_lower:
        return False
    # Default to False for unrecognized status
    return False
