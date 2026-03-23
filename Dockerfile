FROM nginx:latest

ENV PYTHONDONTWRITEBYTECODE=1 \
                PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
                python3 \
                python3-fastapi \
                python3-uvicorn \
                python3-pydantic \
                python3-starlette \
                python3-httpx \
                ca-certificates \
        && rm -rf /var/lib/apt/lists/*

COPY . .

EXPOSE 8000

CMD ["python3", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
