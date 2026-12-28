# place-ingest — TourAPI 개요 수집 + 외부 콘텐츠 수집 CronJob (ADR-0070).
#
# 표준 라이브러리만 쓰고, 예외는 시장 지도 잡(market-osm)이 OSM 파일을 읽는 osmium 하나다.
FROM python:3.11-slim

# libexpat1: osmium 휠이 링크하는데 slim 이미지에는 없다.
RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir --root-user-action=ignore osmium==4.4.0

WORKDIR /app
COPY src ./src

ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "-m", "src.main"]
CMD ["--job=stats"]
