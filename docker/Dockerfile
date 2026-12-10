# build dependencies 
FROM python:3.11-slim AS builder

WORKDIR /app

COPY app/requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# final image
FROM python:3.11-slim

WORKDIR /app

# copy installed libraries from the first stage
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

#copy application code 
COPY app/ .

# environement variables 
ENV DB_HOST=db \
    DB_PORT=3306 \
    DB_NAME=myapp \
    DB_USER=appuser \
    DB_PASSWORD=apppass

# المنفذ الذي يستمع عليه التطبيق
EXPOSE 5000

# health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

#run the aplication 
CMD ["python", "app.py"]