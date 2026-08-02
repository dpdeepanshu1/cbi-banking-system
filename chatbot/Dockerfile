FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY chatbot_server.py .
EXPOSE 5005
CMD gunicorn --bind 0.0.0.0:$PORT chatbot_server:app