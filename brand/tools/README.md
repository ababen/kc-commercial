# Brand tools

Scripts that produced the Version D logo files and the Google Docs templates.

- `logo.py`: outlines the logo from Barlow Condensed ExtraBold and Montserrat Bold TTFs (fontTools) into `brand/logo/*.svg`.
- `rast.js`: renders the SVGs to 2x PNGs with Playwright.
- `img.js`: renders the cover banners, header strip and band images used in the templates.
- `build.py`: builds the .docx templates (python-docx). They were uploaded to Google Drive, AA Templates > Daniel Commercial Brand (Version D), and converted to Google Docs.

Paths inside the scripts point at a scratch folder; adjust before re-running.
