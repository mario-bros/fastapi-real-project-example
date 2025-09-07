# syntax=docker/dockerfile:1

FROM python:3.8-slim-buster

WORKDIR /insights/external_client/app

# update, upgrade and install packages
RUN apt-get update && apt-get install -y --no-install-recommends apt-utils
RUN apt-get upgrade -y
RUN apt-get install -y vim

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "--bind", "0.0.0.0:5010", "server.wsgi:app"]