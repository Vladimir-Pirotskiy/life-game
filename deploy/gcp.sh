#!/usr/bin/env bash
# Prepares a Google Cloud project for the game, builds the image and prints the deploy command.
# Safe to run again: every step skips what already exists.
#
#   deploy/gcp.sh setup PROJECT_ID [REGION]   enable APIs, create the image repository and secrets
#   deploy/gcp.sh build PROJECT_ID [REGION]   build the container image with Cloud Build
#   deploy/gcp.sh show  PROJECT_ID [REGION]   print the deploy command (it does not deploy)
#
# gcloud runs under its own configuration ("life"), so the default one is never touched.
set -euo pipefail

export CLOUDSDK_ACTIVE_CONFIG_NAME="${CLOUDSDK_ACTIVE_CONFIG_NAME:-life}"

STEP="${1:?usage: deploy/gcp.sh setup|build|show PROJECT_ID [REGION]}"
PROJECT="${2:?usage: deploy/gcp.sh setup|build|show PROJECT_ID [REGION]}"
REGION="${3:-asia-southeast1}"
SERVICE=life
SECRETS=(life-database-url life-clerk-jwt-key)
IMAGE="${REGION}-docker.pkg.dev/${PROJECT}/${SERVICE}/${SERVICE}"

g() { gcloud --project "$PROJECT" --quiet "$@"; }

number() { g projects describe "$PROJECT" --format='value(projectNumber)'; }

setup() {
  g services enable run.googleapis.com cloudbuild.googleapis.com \
    artifactregistry.googleapis.com secretmanager.googleapis.com

  g artifacts repositories describe "$SERVICE" --location "$REGION" >/dev/null 2>&1 ||
    g artifacts repositories create "$SERVICE" --location "$REGION" \
      --repository-format docker --description "Life game images"

  # The service reads its secrets as this account; it gets read access to these two only.
  local account
  account="$(number)-compute@developer.gserviceaccount.com"
  for secret in "${SECRETS[@]}"; do
    g secrets describe "$secret" >/dev/null 2>&1 ||
      g secrets create "$secret" --replication-policy automatic
    g secrets add-iam-policy-binding "$secret" \
      --member "serviceAccount:${account}" --role roles/secretmanager.secretAccessor >/dev/null
  done

  cat <<TEXT

Setup is done. Put the two values into the secrets yourself, so they pass through nobody else:

  # the Neon connection string, copied to the clipboard
  pbpaste | CLOUDSDK_ACTIVE_CONFIG_NAME=life gcloud --project $PROJECT secrets versions add life-database-url --data-file=-

  # Clerk's "JWKS Public Key" (PEM), copied to the clipboard
  pbpaste | CLOUDSDK_ACTIVE_CONFIG_NAME=life gcloud --project $PROJECT secrets versions add life-clerk-jwt-key --data-file=-

Then: deploy/gcp.sh build $PROJECT $REGION
TEXT
}

build() {
  # A cold Rust release build takes longer than Cloud Build's default ten minutes.
  g builds submit --tag "$IMAGE" --timeout 45m .
}

show() {
  local url
  url="https://${SERVICE}-$(number).${REGION}.run.app"
  cat <<TEXT
The game will be served at: $url
Add that address to the Clerk application's allowed origins, then run:

  CLOUDSDK_ACTIVE_CONFIG_NAME=life gcloud --project $PROJECT run deploy $SERVICE \\
    --image $IMAGE --region $REGION --allow-unauthenticated \\
    --min-instances 0 --max-instances 2 --cpu 1 --memory 512Mi \\
    --set-env-vars "CLERK_PUBLISHABLE_KEY=PASTE_PUBLISHABLE_KEY,APP_ORIGINS=$url" \\
    --set-secrets "DATABASE_URL=life-database-url:latest,CLERK_JWT_KEY=life-clerk-jwt-key:latest"
TEXT
}

case "$STEP" in
  setup) setup ;;
  build) build ;;
  show) show ;;
  *) echo "unknown step: $STEP" >&2; exit 2 ;;
esac
