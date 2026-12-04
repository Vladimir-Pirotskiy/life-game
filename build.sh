#!/bin/bash
# Vercel runs this file by itself: its Rust builder looks for ./build.sh and runs it right
# before compiling api/app.rs. Nothing else calls it; for a local run see README.
#
# It prepares what the builder cannot: the browser bundle and the asset bundle. The asset
# bundle must come from the very build Vercel ships, so the function is compiled here and the
# builder's own `cargo build` that follows finds nothing left to do.
set -euo pipefail

export PATH="$HOME/.cargo/bin:$PATH"
# The builder compiles with exactly this value. A different one would rebuild everything.
export RUSTFLAGS="${RUSTFLAGS:-}"

# 1. The browser bundle (UI SDK elements and the small page script).
command -v bun >/dev/null || npm install --global bun@1
bun install --frozen-lockfile
bun run build:ui

# 2. The Topcoat CLI. Vercel keeps target/release/build between builds, so it is installed
#    there once; if that cache is ever dropped, this line installs it again.
tools="$PWD/target/release/build/life-tools"
[ -x "$tools/bin/topcoat" ] || cargo install topcoat-cli --version 0.11.0 --locked --root "$tools"

# 3. The function and its assets. vercel.json ships dist/assets next to the executable.
cargo build --release --locked --bin life-vercel
rm -rf dist/assets
"$tools/bin/topcoat" asset bundle --release --bin life-vercel --out dist/assets
