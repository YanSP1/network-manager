FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && mkdir /state && chown 10001 /state
COPY app.py network.html ./
USER 10001
ENV INVENTORY_DB=/state/inventory.sqlite3
CMD ["python","-m","uvicorn","app:app","--host","0.0.0.0"]
