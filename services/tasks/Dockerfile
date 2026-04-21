FROM python:3.11-slim
WORKDIR /app
COPY shared/ /app/shared/
RUN pip install -e /app/shared/
COPY services/tasks/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/tasks/app/ /app/app/
COPY services/tasks/alembic.ini /app/alembic.ini
COPY services/tasks/alembic/ /app/alembic/
EXPOSE 8002
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
