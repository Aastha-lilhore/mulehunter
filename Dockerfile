FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 app
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY --chown=app:app src ./src
COPY --chown=app:app static ./static
COPY --chown=app:app deploy ./deploy
COPY --chown=app:app models ./models
RUN chown app:app /app
USER app
ENV WARM_PATH=deploy/warm.csv.gz WARM_FRAC=1.0 MAX_ROWS=5000 MAX_PAIRS=300000 RATE_LIMIT=60
EXPOSE 8000
CMD ["sh", "-c", "python -m uvicorn --app-dir src api:app --host 0.0.0.0 --port ${PORT:-8000}"]