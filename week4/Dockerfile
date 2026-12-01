FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY week3/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY week3 ./week3

EXPOSE 8000

CMD ["uvicorn", "week3.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
COPY week4/web ./week4/web
