from settings import config
from urllib.parse import urlparse, parse_qs, urlencode
from typing import Optional
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from webdriver_manager.firefox import GeckoDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import os
import shutil
import logging


def run_automated_browser_login(sso_start_url: str, callback_base_url: str) -> str:
    temp_profile_dir = "./temp_firefox_profile"
    os.makedirs(temp_profile_dir, exist_ok=True)

    options = Options()
    options.add_argument("--headless")
    options.add_argument("-profile")
    options.add_argument(temp_profile_dir)

    try:
        logging.info(f"Navigating browser to SSO start URL...")

        driver = webdriver.Firefox(
            service=Service(GeckoDriverManager().install()), options=options
        )
        driver.get(sso_start_url)

        username_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[id='username-textfield']")
            )
        )
        username_field.send_keys(config.MATRIX_BOT_USER)

        password_field = driver.find_element(
            By.CSS_SELECTOR, "input[id='password-textfield']"
        )
        password_field.send_keys(config.MATRIX_BOT_PASS)

        submit_button = driver.find_element(
            By.CSS_SELECTOR, "button[id='sign-in-button']"
        )
        submit_button.click()

        try:
            approve_btn = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button[id='openid-consent-accept']")
                )
            )
            approve_btn.click()
        except Exception:
            pass

        try:
            continue_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "auth-continue-link"))
            )
            continue_btn.click()
        except Exception:
            pass

        logging.info("Awaiting final loop redirect back to your app callback...")
        WebDriverWait(driver, 15).until(EC.url_contains(callback_base_url))

        return driver.current_url

    finally:
        driver.quit()
        shutil.rmtree(temp_profile_dir)


def generate_matrix_sso_url(homeserver_url: str, client_callback_url: str) -> str:
    base_url = homeserver_url.rstrip("/")
    endpoint = f"{base_url}/_matrix/client/v3/login/sso/redirect"
    params = {"redirectUrl": client_callback_url}

    return f"{endpoint}?{urlencode(params)}"


def extract_login_token_from_url(redirect_url: str) -> Optional[str]:
    parsed_url = urlparse(redirect_url)
    query_params = parse_qs(parsed_url.query)

    token_list = query_params.get("loginToken")
    if token_list:
        return token_list[0]

    logging.error("'loginToken' parameter not found in the URL.")
    return None


def get_login_token() -> Optional[str]:
    CALLBACK_URL = "https://localhost/callback"

    sso_link = generate_matrix_sso_url(
        config.MATRIX_SERVER,
        CALLBACK_URL,
    )

    captured_url = run_automated_browser_login(sso_link, CALLBACK_URL)
    token = extract_login_token_from_url(captured_url)

    return token
