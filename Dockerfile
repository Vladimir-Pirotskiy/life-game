# syntax=docker/dockerfile:1
# One container: the Rust server with its assets beside it. Built for Google Cloud Run,
# runs anywhere a container does.

# 1. The browser bundle (UI SDK elements and the small page script).
FROM oven/bun:1 AS web
WORKDIR /src
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile
COPY web ./web
RUN bun run build:ui

# 2. The server. The Topcoat CLI collects fonts, CSS and scripts into the asset bundle; it must
#    run on the same build as the binary, or the hashed file names will not match.
FROM rust:1.99-bookworm AS build
WORKDIR /src
RUN cargo install topcoat-cli --version 0.11.0 --locked
COPY Cargo.toml Cargo.lock rust-toolchain.toml build.rs styles.css ./
COPY src ./src
COPY api ./api
COPY migrations ./migrations
COPY --from=web /src/assets ./assets
RUN cargo build --release --locked --bin life && topcoat asset bundle --release --bin life

# 3. What actually runs: no shell, no package manager, not root.
FROM gcr.io/distroless/cc-debian12:nonroot
WORKDIR /app
COPY --from=build /src/target/release/life ./life
COPY --from=build /src/target/release/assets ./assets
ENV HOST=0.0.0.0 PORT=8080
EXPOSE 8080
ENTRYPOINT ["/app/life"]
