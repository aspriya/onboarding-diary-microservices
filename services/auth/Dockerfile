FROM python:3.11-slim

WORKDIR /app

COPY shared/ /app/shared/
RUN pip install -e /app/shared/

COPY services/auth/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/auth/app/ /app/app/
COPY services/auth/alembic.ini /app/alembic.ini
COPY services/auth/alembic/ /app/alembic/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
