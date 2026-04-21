FROM python:3.11-slim
WORKDIR /app
COPY shared/ /app/shared/
RUN pip install -e /app/shared/
COPY services/issues/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/issues/app/ /app/app/
COPY services/issues/alembic.ini /app/alembic.ini
COPY services/issues/alembic/ /app/alembic/
EXPOSE 8003
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
