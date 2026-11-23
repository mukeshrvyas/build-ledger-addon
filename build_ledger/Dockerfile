FROM python:3.11-slim

WORKDIR /app

# Home Assistant passes the system time zone in TZ; this is only the fallback.
ENV TZ=Australia/Sydney \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

COPY www/server.py /app/server.py
COPY www/ /app/www/
COPY fetch_vendor.py /app/fetch_vendor.py
COPY run.sh /run.sh

# Bundle the receipt-scanning and QR-code libraries (checksum-verified). If the build machine is
# offline this step is skipped and the app loads the same versions from jsDelivr instead.
RUN python3 /app/fetch_vendor.py /app/www \
    || echo "WARNING: could not bundle scanning libraries; the app will load them from the internet"

RUN sed -i 's/\r$//' /run.sh && chmod a+x /run.sh

EXPOSE 8099

CMD ["/run.sh"]
