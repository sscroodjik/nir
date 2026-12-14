FROM python:3.12-slim
WORKDIR /app
COPY engine.py app.py ./
COPY data data
COPY web web
COPY results/panel.csv results/panel.csv
ENV HOST=0.0.0.0
EXPOSE 8501
CMD ["python", "app.py"]
