FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
COPY backend backend
RUN pip install --no-cache-dir .
COPY docs docs
COPY contracts contracts
COPY frontend frontend
RUN useradd --create-home --uid 10001 katalyse && mkdir /data && chown katalyse /data
USER katalyse
ENV PYTHONPATH=/app/backend KATALYSE_DATABASE_URL=sqlite:////data/katalyse.db
EXPOSE 8000
CMD ["uvicorn", "katalyse.api:app", "--host", "0.0.0.0", "--port", "8000"]
