FROM python:3.12-slim-bookworm

WORKDIR /app
COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY app/ /app/
#CMD ["python", "-u", "main_cli.py"]