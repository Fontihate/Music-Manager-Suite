"""python test_suite.py: sin abrir el navegador ni conectarse a ninguna web."""

from unittest.mock import MagicMock, patch

import aoty_screaper as a
import checker_discos as c

# Páginas: el número va antes de los filtros
U = "https://x.org/2026/releases/march-03/?genre=14&type=lp"
assert a.url_pagina(U, 1) == U
assert a.url_pagina(U, 3) == "https://x.org/2026/releases/march-03/3/?genre=14&type=lp"
assert a.url_pagina("https://x.org/2026/releases/", 2) == "https://x.org/2026/releases/2/"

# Si la web devuelve siempre la misma página, acaba y no repite discos
page = "".join(f'<div class="albumBlock"><a href="/album/{i}">x</a></div>' for i in range(60))
scraper = MagicMock(**{"get.return_value": MagicMock(status_code=200, text=page)})
with (
    patch.object(a.cloudscraper, "create_scraper", return_value=scraper),
    patch.object(a.time, "sleep"),
    patch.object(a, "obtener_datos_album", side_effect=lambda s, u: u),
):
    assert len(a.ejecutar_scraper(U)) == 60 and scraper.get.call_count == 2

# Un fallo de la web no es «falta»
discos = [{"Artista": "A", "Álbum": n} for n in ("Está", "Falta", "Rota", "Split X / Y", "self-titled")]
buscado = []


def buscar(driver, termino):
    buscado.append(termino)
    if termino == "Rota":
        raise TimeoutError
    return termino in ("Está", "A")


with (
    patch.object(c, "iniciar_driver"),
    patch.object(c, "login_spam"),
    patch.object(c, "buscar_en_web", side_effect=buscar),
):
    faltan, sin_comprobar = c.ejecutar_checker(discos, "u", "p", "Metal")
assert [d["Álbum"] for d in faltan] == ["Falta"] and faltan[0]["Género"] == "Metal"
assert [d["Álbum"] for d in sin_comprobar] == ["Rota"] and buscado[-1] == "A"

# Web caída: deja de insistir
with (
    patch.object(c, "iniciar_driver"),
    patch.object(c, "login_spam"),
    patch.object(c, "buscar_en_web", side_effect=TimeoutError) as b,
):
    faltan, sin_comprobar = c.ejecutar_checker([{"Artista": "A", "Álbum": str(i)} for i in range(50)], "u", "p")
assert not faltan and len(sin_comprobar) == 50 and b.call_count == c.MAX_FALLOS

# Si no se puede entrar, se dice y se cierra el navegador
with patch.object(c, "iniciar_driver") as d, patch.object(c, "login_spam", side_effect=RuntimeError("login")):
    try:
        c.ejecutar_checker(discos, "u", "p")
        raise SystemExit("un login fallido no puede contar como «todo al día»")
    except RuntimeError:
        d.return_value.quit.assert_called_once()
print("ok")
