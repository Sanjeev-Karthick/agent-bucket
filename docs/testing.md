# Test plan

`make check` runs Python lint/format/type checks and unit/API tests, plus UI lint,
types, tests and build. The default suite uses synthetic text and hash embeddings.
It checks auth on both transports, MCP discovery/calls, search modes, incremental
sync/deletion, input limits, queue deduplication and restart recovery.

## Optional model smoke tests

```sh
uv sync --frozen --extra dev --extra inference --extra parsing
uv run --frozen --extra dev --extra inference --extra parsing pytest -m models
```

The Docling test extracts a known sentence from a synthetic one-page PDF.
The FastEmbed test embeds a sample document and query and checks both vectors
against the configured dimension. Neither test uses a hosted inference API.
`make test` excludes this marker.

A cold run downloads Docling's PDF pipeline model assets and the configured
FastEmbed model, so allow network access and local cache space. Docling reuses
its Hugging Face cache between runs. FastEmbed stores weights under
`AB_DATA_DIR/models` in the application. Its test uses a fresh pytest data
directory for isolation. The caches and model binaries stay out of the repo.
Check the model licenses before using the assets in your own deployment.
The default embedding model is listed in [its model card](https://huggingface.co/BAAI/bge-small-en-v1.5).

## MinIO integration

```sh
docker compose -f compose.minio.yaml up -d
make integration
make seed
```

Wait for MinIO to accept connections on localhost:9000 before the tests. The test
creates a uniquely named bucket, uploads synthetic text, syncs through the real S3
adapter, queries BM25 and deletes only its own objects/bucket. MinIO credentials are
local fixtures. The MinIO fixture builds the pinned upstream
`RELEASE.2025-10-15T17-29-55Z` source because the upstream registry images are no longer
available. Its initial Go build can take several minutes. MinIO remains separately
licensed under AGPL-3.0; it is a test dependency and is not bundled into agent-bucket.
See [upstream source distribution](https://github.com/minio/minio#source-only-distribution).

Expanded integration acceptance plan before stable release:

- Paginated prefix listing, Unicode/quoted object names and opaque multipart ETags.
- Changed content, overwrite during read (`IfMatch` failure), missing and deleted objects.
- Denied list/read, expired credentials, retries, unavailable endpoint and oversized files.
- Kill during pending index replacement; restart and converge without duplicate chunks.
- Additional Docling DOCX/HTML coverage and warm-cache offline acceptance.
- Restore a stopped-volume backup and compare known queries and document counts.
- Auth rejection, malformed MCP messages and browser console flows across supported OSes.

CI cannot prove these unimplemented acceptance cases. A reproducible evaluation corpus is a useful follow-up.
