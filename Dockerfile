FROM python:3.12-slim
WORKDIR /work
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
# root 以外のユーザーで動かす
USER 1001
EXPOSE 8080
CMD ["python", "-m", "app.server"]
