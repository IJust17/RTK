FROM python:3.12-slim

WORKDIR /app
COPY hw02/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY hw02/main.py .
USER 10001
EXPOSE 5555
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5555"]
