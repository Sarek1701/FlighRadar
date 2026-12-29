FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git build-essential pkg-config librtlsdr-dev libncurses-dev
RUN git clone --depth 1 -b v11.1 https://github.com/flightaware/dump1090 /src
RUN make -C /src -j"$(nproc)" RTLSDR=yes BLADERF=no HACKRF=no LIMESDR=no SOAPYSDR=no dump1090

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends librtlsdr0 libncurses6 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/dump1090 /usr/local/bin/dump1090
CMD ["dump1090", "--device-type", "rtlsdr", "--net", "--net-bind-address", "0.0.0.0", "--net-ro-port", "30002", "--quiet"]