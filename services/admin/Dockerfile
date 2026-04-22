FROM python:3.11-slim

WORKDIR /app

COPY shared/ /app/shared/
RUN pip install -e /app/shared/

COPY services/admin/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/admin/app/ /app/app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8008"]
