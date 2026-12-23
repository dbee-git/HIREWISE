FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt requirements-full.txt ./
RUN pip install --no-cache-dir -r requirements-full.txt
COPY app.py api.py ./
COPY src ./src
COPY sql ./sql
COPY results ./results
RUN python -m src.rebuild --small
EXPOSE 8501 8000
CMD ["streamlit","run","app.py","--server.port","8501","--server.address","0.0.0.0"]
