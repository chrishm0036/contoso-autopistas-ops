# Agent instructions

- Read `README.md` and the relevant source before changing anything.
- Architecture: `app/main.py` = HTTP routes only; `app/service.py` = business logic; `app/models.py` = Pydantic models; `app/data/seed.json` = fictional seed data; `app/static/` = frontend.
- UI text is in Spanish. Keep the app small: no database, no frontend framework, no new dependencies.
- Every behavioural change needs tests. Run `pytest -v --cov=app --cov-fail-under=80`.
- Render user-controlled text with `textContent`, never `innerHTML`.
- Never add secrets or real customer data. All data is fictional.
- Open a pull request; never merge or deploy yourself.
