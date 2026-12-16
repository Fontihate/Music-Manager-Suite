<div align="center">

# 🎵 Music Manager Suite

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white) ![Selenium](https://img.shields.io/badge/Selenium-43B02A?style=for-the-badge&logo=selenium&logoColor=white) ![MusicBrainz](https://img.shields.io/badge/MusicBrainz-BA478F?style=for-the-badge&logo=musicbrainz&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

[![test](https://github.com/Fontihate/Music-Manager-Suite/actions/workflows/test.yml/badge.svg)](https://github.com/Fontihate/Music-Manager-Suite/actions/workflows/test.yml)

</div>

Aplicación web para mantener al día un catálogo musical: busca los lanzamientos de un mes, comprueba cuáles faltan en tu colección y completa sus datos.

> **English:** Streamlit app to keep a music catalogue up to date. It collects new releases from AlbumOfTheYear, checks with headless Selenium which ones your collection is missing, and fills in metadata from MusicBrainz.

![Pantalla de búsqueda de lanzamientos](docs/scraper.png)
<p align="center"><sub>La aplicación, con datos de ejemplo</sub></p>

## ✨ Los tres pasos

1. **Buscar.** Filtra por año, mes, género y tipo. Los géneros se cargan de los que hay de verdad ese mes.
2. **Comprobar.** Un navegador sin ventana busca cada disco en tu colección. Entiende los homónimos y se salta los *splits*.
3. **Completar.** Añade el país del artista desde MusicBrainz, corrige lo que quieras en la tabla y descarga el CSV.

## 🧭 Cómo funciona

```mermaid
flowchart LR
    A[AlbumOfTheYear] -->|scraping| B[Lanzamientos]
    B -->|Selenium| C{¿En la colección?}
    C -- No --> D[Faltantes]
    C -. fallo de la web .-> E[Sin comprobar]
    D -->|MusicBrainz| F[Tabla editable] --> G[(CSV)]
```

## 🚀 Instalar

```bash
git clone https://github.com/Fontihate/Music-Manager-Suite.git
cd Music-Manager-Suite
cp .env.example .env        # usuario y contraseña de SpamMusic
docker compose up -d --build
```

Y abre <http://localhost:8501>. Sin Docker hacen falta Python 3.10 o superior y Chrome: `pip install -r requirements.txt && streamlit run app.py`.

## 📁 Estructura

| Archivo | Qué hace |
|---|---|
| `app.py` | Interfaz con Streamlit |
| `aoty_screaper.py` | Lanzamientos de AlbumOfTheYear |
| `checker_discos.py` | Comprobación con Selenium |
| `test_suite.py` | Pruebas |

## 🧠 Decisiones técnicas

- **Un fallo no es un «falta».** Si la web no responde, el disco sale aparte como *sin comprobar*, y tras tres fallos seguidos deja de insistir.
- **Las claves se quedan fuera.** Ni el repositorio ni la imagen de Docker incluyen el `.env`.
- **Educado con las APIs.** Una petición por segundo a MusicBrainz, identificándose, como piden sus normas.

## 🧪 Pruebas

`python test_suite.py`: no abre el navegador ni se conecta a ninguna web.

> Diseñado, estructurado y supervisado por mí, con herramientas de IA como asistente de código.

## 📄 Licencia

[MIT](LICENSE) · Hecho por [Fontihate](https://github.com/Fontihate)
