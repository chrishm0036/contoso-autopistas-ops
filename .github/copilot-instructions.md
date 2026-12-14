# Instrucciones para Copilot (Centro de Operaciones)

- La interfaz y los textos visibles están en **español**. El código y los nombres técnicos pueden estar en inglés o español, pero de forma coherente con lo existente.
- Mantén la aplicación pequeña: Python 3.12, FastAPI, Pydantic y HTML/CSS/JavaScript simples. Sin base de datos, sin frameworks de frontend, sin dependencias nuevas.
- `app/main.py` solo contiene rutas HTTP; la lógica de negocio va en `app/service.py`; los modelos en `app/models.py`; los datos de ejemplo (ficticios) en `app/data/seed.json`.
- Todo cambio de comportamiento debe llevar **tests** (`pytest`). La cobertura mínima es 80 %.
- Accesibilidad: contraste suficiente, no usar solo el color para indicar prioridad, diseño responsive.
- Pinta texto del usuario con `textContent`; nunca con `innerHTML`.
- **Nunca** incluyas secretos, claves ni datos reales de clientes. Todos los datos son ficticios.
- No hagas merge ni despliegues: abre una pull request y espera la revisión humana y las comprobaciones.
