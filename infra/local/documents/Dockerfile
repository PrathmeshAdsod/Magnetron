FROM python@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY requirements.txt /opt/requirements.txt
RUN python -m pip install --no-cache-dir --no-deps --require-hashes -r /opt/requirements.txt
COPY parse_document.py /opt/parse_document.py
ARG PARSER_DIGEST
LABEL io.magnetron.document-parser=$PARSER_DIGEST
USER 65534:65534
ENTRYPOINT ["python", "-I", "-B", "/opt/parse_document.py"]
