FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY core ./core
COPY policies ./policies
COPY apps ./apps
EXPOSE 8000
CMD ["uvicorn", "main:app", "--app-dir", "apps/gate-api", "--host", "0.0.0.0", "--port", "8000"]
