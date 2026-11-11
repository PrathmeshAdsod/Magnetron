FROM python@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg python3-pil && rm -rf /var/lib/apt/lists/*
COPY inspect_media.py /opt/inspect_media.py
ARG PARSER_DIGEST
LABEL io.magnetron.parser=$PARSER_DIGEST
USER 65534:65534
ENTRYPOINT ["/usr/bin/python3", "-I", "-B", "/opt/inspect_media.py"]
