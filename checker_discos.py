import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException

VARIACIONES_SELF_TITLED = [
    "self titled",
    "self-titled",
    "selftitled",
    "self_titled",
    "(self-titled)",
    "[self-titled]",
    "s/t",
    "st",
    "homonimo",
]

URL_LISTA = "https://spammusic.netlify.app/disc-list"
BUSCADOR = (By.CSS_SELECTOR, "input[placeholder='Buscar álbum o artista...']")
CLAVE = (By.XPATH, "//input[@type='password']")
MAX_FALLOS = 3  # seguidos: la web se ha caído, no merece la pena seguir


def iniciar_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # En Docker, el Chromium del contenedor; fuera, el que encuentre Selenium
    if os.getenv("CHROME_BIN"):
        options.binary_location = os.environ["CHROME_BIN"]

    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)
    return driver


def login_spam(driver, user, password, wait_time=15):
    """Entra en la web. Lanza un error si no llega al buscador."""
    wait = WebDriverWait(driver, wait_time)
    driver.get(URL_LISTA)
    wait.until(EC.any_of(EC.visibility_of_element_located(BUSCADOR), EC.visibility_of_element_located(CLAVE)))

    if driver.find_elements(*CLAVE):
        input_user = driver.find_element(By.XPATH, "//input[@type='text' or @type='email']")
        input_pass = driver.find_element(*CLAVE)
        input_user.clear()
        input_user.send_keys(user)
        input_pass.clear()
        input_pass.send_keys(password)
        input_pass.send_keys(Keys.RETURN)
        time.sleep(2)
        driver.get(URL_LISTA)
    try:
        wait.until(EC.visibility_of_element_located(BUSCADOR))
    except TimeoutException:
        raise RuntimeError("No se ha podido entrar en SpamMusic. Revisa SPAM_USER y SPAM_PASS.") from None


def buscar_en_web(driver, termino, espera=3):
    """True si alguna ficha contiene el texto buscado. Un fallo lanza error: no es lo mismo que «falta»."""
    search_input = WebDriverWait(driver, 10).until(EC.presence_of_element_located(BUSCADOR))

    search_input.clear()
    search_input.send_keys(Keys.CONTROL + "a")
    search_input.send_keys(Keys.DELETE)
    search_input.send_keys(termino)

    time.sleep(0.1)
    search_input.send_keys(" ")
    time.sleep(0.1)
    search_input.send_keys(Keys.BACKSPACE)

    time.sleep(espera)

    cards = driver.find_elements(By.CLASS_NAME, "card")
    return any(termino.lower() in card.text.lower() for card in cards)


def ejecutar_checker(lista_discos, user, password, genero_default="", callback_progress=None):
    """Devuelve (faltantes, sin_comprobar). Lanza un error si no se puede entrar en la web."""
    faltantes, sin_comprobar = [], []
    total = len(lista_discos)
    fallos = 0

    print("🚀 Iniciando checker (modo headless)...")
    driver = iniciar_driver()

    try:
        login_spam(driver, user, password)

        for i, disco in enumerate(lista_discos):
            # str(): las celdas vacías de un CSV llegan como NaN
            artista = str(disco.get("Artista", "")).strip()
            album = str(disco.get("Álbum", "")).strip()

            if callback_progress:
                callback_progress(i + 1, total, album)

            if "split" in album.lower():
                continue

            termino = artista if album.lower() in VARIACIONES_SELF_TITLED else album

            if fallos >= MAX_FALLOS:
                sin_comprobar.append(disco)
                continue
            try:
                encontrado = buscar_en_web(driver, termino)
                fallos = 0
            except Exception as e:
                print(f"   ⚠️ SIN COMPROBAR: {album} ({type(e).__name__})")
                fallos += 1
                sin_comprobar.append(disco)
                continue

            if not encontrado:
                print(f"   ❌ FALTA: {album}")
                genero_final = disco.get("Género") if disco.get("Género") not in ["N/A", "", None] else genero_default

                faltantes.append(
                    {
                        "Artista": artista,
                        "Álbum": album,
                        "Género": genero_final,
                        "Fecha": disco.get("Fecha", ""),
                        "Spotify URL": disco.get("Spotify URL", ""),
                    }
                )
    finally:
        driver.quit()

    return faltantes, sin_comprobar
