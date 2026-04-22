FROM python:3.11-slim
WORKDIR /app
COPY shared/ /app/shared/
RUN pip install -e /app/shared/
COPY services/checklists/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/checklists/app/ /app/app/
COPY services/checklists/alembic.ini /app/alembic.ini
COPY services/checklists/alembic/ /app/alembic/
EXPOSE 8006
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8006"]
