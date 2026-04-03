FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app
CMD ["sanic", "app.__init__.app", "--host=0.0.0.0", "--port=8000"]