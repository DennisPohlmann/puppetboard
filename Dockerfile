# Puppetboard - container image.
#
#   docker build -t puppetboard .
#   docker run -d -p 127.0.0.1:8080:8080 -e PUPPETDB_HOST=puppetdb \
#     -e SECRET_KEY=... puppetboard
#
# Base image (official Python on Alpine) pinned by digest, so Dependabot can
# update it (a new digest behind the same tag is an Alpine or Python patch). All compiled dependencies come as musl
# wheels, so no compiler is installed. Packages come only from the hashed
# requirements-image.txt, the build backend included.
FROM python:3.15-alpine@sha256:8cec9d3b3500a37c019f8688183b2416eef3b243d5b2ca2c080a58db15762f20 AS build
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_ROOT_USER_ACTION=ignore
WORKDIR /src
COPY . .
RUN python -m venv /opt/puppetboard \
 && /opt/puppetboard/bin/pip install --no-cache-dir --prefer-binary --require-hashes --no-deps -r requirements-image.txt \
 && /opt/puppetboard/bin/pip install --no-cache-dir --no-deps --no-build-isolation . \
 && /opt/puppetboard/bin/pip check \
 && /opt/puppetboard/bin/pip uninstall -y poetry-core pip

# Run-time root file system without BusyBox and apk: nothing runs a shell at
# run time (HEALTHCHECK and ENTRYPOINT are exec form), so the shell is only
# attack surface and a steady source of scanner alerts.
# Packages come signed from the base image's repositories at their newest
# version (Alpine security updates newer than the base image); the libraries
# are the ones the official image lists for its Python (.python-rundeps).
# pip and ensurepip are not needed at run time and only add packages (their
# vendored urllib3, msgpack, setuptools copies) to the image scan.
RUN mkdir -p /rootfs/etc/apk \
 && cp -a /etc/apk/keys /etc/apk/repositories /rootfs/etc/apk/ \
 && apk add --no-cache --initdb --no-scripts --root /rootfs \
      alpine-baselayout-data ca-certificates-bundle tzdata \
      $(apk info -R .python-rundeps | grep '^so:') \
 && rm -rf /rootfs/etc/apk/keys /rootfs/etc/apk/repositories \
 && install -d -m 1777 /rootfs/tmp \
 && install -d -o 10001 -g 10001 /rootfs/home/puppetboard \
 && echo 'puppetboard:x:10001:10001::/home/puppetboard:/sbin/nologin' >> /rootfs/etc/passwd \
 && echo 'puppetboard:x:10001:' >> /rootfs/etc/group \
 && python -m pip uninstall -y --root-user-action=ignore pip \
 && rm -rf /usr/local/lib/python3*/ensurepip

FROM scratch
COPY --from=build /rootfs /
COPY --from=build /usr/local /usr/local

LABEL org.opencontainers.image.title="puppetboard" \
      org.opencontainers.image.description="Puppetboard - web frontend, read-only JSON API and MCP server for PuppetDB" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.source="https://github.com/DennisPohlmann/puppetboard"

ENV PATH=/opt/puppetboard/bin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    LANG=C.UTF-8 \
    PUPPETBOARD_PORT=8080 \
    PUPPETBOARD_HOST=0.0.0.0 \
    PUPPETBOARD_STATUS_ENDPOINT=/status \
    PUPPETBOARD_SETTINGS=docker_settings.py
COPY --from=build /opt/puppetboard /opt/puppetboard
COPY Dockerfile /

USER puppetboard
EXPOSE 8080
HEALTHCHECK --interval=1m --timeout=5s --start-period=10s CMD ["python", "-m", "puppetboard.healthcheck"]

# ASGI worker: serves the web UI, the JSON API (ENABLE_API) and the MCP server
# (ENABLE_MCP). Port, workers and URL prefix come from the environment, see
# puppetboard/gunicorn_conf.py.
ENTRYPOINT ["gunicorn", "-c", "python:puppetboard.gunicorn_conf"]
CMD ["puppetboard.asgi:app"]
