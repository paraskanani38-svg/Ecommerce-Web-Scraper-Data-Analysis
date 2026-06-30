# Contributing to E-commerce Web Scraper and Data Analysis Dashboard

Thanks for your interest in this project! Contributions, suggestions, and bug reports are welcome.

## How to Contribute

1. **Fork** this repository and clone it locally.
2. Create a new branch for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. Set up your environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Make your changes. Please follow the existing code style:
   - Follow **PEP8** formatting.
   - Add a docstring to any new function explaining what it does, its
     arguments, and its return value.
   - Use the shared logger (`src/logger.py`) instead of `print()` for any
     status messages.
   - Add settings (URLs, paths, thresholds) to `config.py` rather than
     hard-coding them inside a script.
5. Test your changes:
   ```bash
   python main.py
   ```
6. Commit and push:
   ```bash
   git commit -m "Add: short description of your change"
   git push origin feature/your-feature-name
   ```
7. Open a Pull Request describing what you changed and why.

## Ideas for Contributions

- Add new chart types to `src/analysis.py`
- Add unit tests (e.g. with `pytest`) for `clean_price()`, `clean_availability()`, etc.
- Add support for scraping additional fields (e.g. product descriptions, images)
- Add a `--pages` command-line argument to `main.py` for scraping a subset of pages during testing
- Improve retry/backoff strategy (e.g. respect `Retry-After` headers)

## Reporting Bugs

Please open an issue with:
- What you expected to happen
- What actually happened (include the relevant lines from `logs/project.log`)
- Steps to reproduce

## Code of Conduct

Be respectful and constructive. This is a learning-focused, portfolio-quality project — feedback aimed at improving code quality is always welcome.
