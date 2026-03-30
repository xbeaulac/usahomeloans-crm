FROM lambci/lambda:build-python3.8
ENV LAMBDA_HOME=/usr/local/lhome
ARG HANDLER_NAME=handler
RUN mkdir -p ${LAMBDA_HOME}/dist
WORKDIR ${LAMBDA_HOME}
COPY requirements.txt .
COPY requirements-dev.txt .
COPY dependencies/psycopg2 ./dist/psycopg2
RUN pip install -t ./dist -r requirements.txt
RUN pip install -t ./dist -r requirements-dev.txt
WORKDIR ${LAMBDA_HOME}/dist
COPY pyproject.toml .
COPY src/ ./src/
COPY test/ ./test/
RUN PYTHONPATH=src/ python -m pytest test/ -k "not integration"
RUN ls -la

