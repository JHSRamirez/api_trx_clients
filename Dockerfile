 FROM python:3.9.21-slim
 ENV PYTHONUNBUFFERED 1
 WORKDIR /code
 COPY ./requirements.txt /code/requirements.txt
 RUN pip install --upgrade pip
 RUN pip install pytest-runner
 RUN pip install -r requirements.txt
 COPY . /code/
 CMD ["python3", "main_predesarrollo.py", "0"]
 EXPOSE 8000
 HEALTHCHECK NONE