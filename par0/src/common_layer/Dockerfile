FROM lambci/lambda:build-python3.8

ENV LAMBDA_HOME=/app
ARG LAYER_NAME=layer

RUN mkdir -p ${LAMBDA_HOME}/src

WORKDIR ${LAMBDA_HOME}/dist
#
# Only do this if you have requirements.txt
#
COPY src/requirements*.txt ./
# Include nativ libraries
# Python runtime version --python 3.9
RUN pip install --target $LAMBDA_HOME/python \
    --platform manylinux2010_x86_64 \
    --implementation cp \
    --python 3.9 \
    --only-binary=:all: \
    --upgrade \
    -r requirements.txt
# Some dependencies bring boto3 in but the Lambda runtimes includes it already, so delete it from the Lambda zipfile
RUN rm -rf $LAMBDA_HOME/python/boto*

WORKDIR $LAMBDA_HOME
COPY src python
#COPY src/lib dist/lib

WORKDIR $LAMBDA_HOME
RUN zip -r ${LAYER_NAME}.zip ./python -x "*.txt"
