FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    GRADIO_SERVER_NAME=0.0.0.0 \
    OLLAMA_BASE_URL=http://ollama:11434

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY rag/ rag/
COPY data/ data/
COPY app.py evaluate.py ./

EXPOSE 7860
CMD ["python", "app.py"]
