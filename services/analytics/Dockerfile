FROM python:3.11-slim
WORKDIR /app
COPY shared/ /app/shared/
RUN pip install -e /app/shared/
COPY services/analytics/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/analytics/app/ /app/app/
EXPOSE 8007
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8007"]
