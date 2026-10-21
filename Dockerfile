FROM python:3.12-alpine
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 BIND=0.0.0.0 PORT=8000 DATABASE_PATH=/data/reports.db
WORKDIR /app
RUN addgroup -g 10001 -S app && adduser -u 10001 -S -G app -H -D app && mkdir /data && chown app:app /data
COPY --chown=app:app app.py /app/app.py
COPY --chown=app:app web /app/web
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1
CMD ["python", "app.py"]
