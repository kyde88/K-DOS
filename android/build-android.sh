#!/usr/bin/env bash
# Build the K-DOS Android debug APK from the pinned GPL-2.0 Android base.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
META="$ROOT/android/upstream.json"
PIN="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream_commit"])' "$META")"
UPSTREAM_URL="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream_repository"])' "$META")"
UPSTREAM_DIR="$(printenv K_DOS_ANDROID_UPSTREAM_DIR 2>/dev/null || true)"
if [ -z "$UPSTREAM_DIR" ]; then
  UPSTREAM_DIR="$ROOT/build/kdos-android-upstream"
fi
OUT_DIR="$ROOT/build/android"

command -v git >/dev/null 2>&1 || { echo "git is required" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "python3 is required" >&2; exit 1; }
python3 -c 'import PIL' >/dev/null 2>&1 || {
  echo "Pillow is required. Install it with: python3 -m pip install Pillow" >&2
  exit 1
}

if [ ! -d "$UPSTREAM_DIR/.git" ]; then
  mkdir -p "$(dirname "$UPSTREAM_DIR")"
  git clone --filter=blob:none "$UPSTREAM_URL" "$UPSTREAM_DIR"
fi

git -C "$UPSTREAM_DIR" fetch --filter=blob:none origin main
git -C "$UPSTREAM_DIR" checkout --detach "$PIN"
git -C "$UPSTREAM_DIR" reset --hard "$PIN"
git -C "$UPSTREAM_DIR" clean -fd

python3 "$ROOT/branding/k-dos/android/apply-kdos-android.py" \
  "$UPSTREAM_DIR" --repo-root "$ROOT"

WQ_ANDROID_SDK="$(printenv WQ_ANDROID_SDK 2>/dev/null || true)"
if [ -z "$WQ_ANDROID_SDK" ]; then
  WQ_ANDROID_SDK="$(printenv ANDROID_SDK_ROOT 2>/dev/null || true)"
fi
if [ -z "$WQ_ANDROID_SDK" ]; then
  WQ_ANDROID_SDK="$(printenv ANDROID_HOME 2>/dev/null || true)"
fi
if [ -z "$WQ_ANDROID_SDK" ] || [ ! -d "$WQ_ANDROID_SDK" ]; then
  echo "Set ANDROID_SDK_ROOT (or WQ_ANDROID_SDK) to a valid Android SDK directory." >&2
  exit 1
fi
export WQ_ANDROID_SDK

ANDROID_NDK_HOME="$(printenv ANDROID_NDK_HOME 2>/dev/null || true)"
if [ -z "$ANDROID_NDK_HOME" ]; then
  ANDROID_NDK_HOME="$WQ_ANDROID_SDK/ndk/30.0.16248370"
fi
export ANDROID_NDK_HOME
export WQ_NDK_HOME="$ANDROID_NDK_HOME"

"$UPSTREAM_DIR/third_party/fetch-sdl2.sh"
# shellcheck source=/dev/null
. "$UPSTREAM_DIR/toolchain/env.sh"
"$UPSTREAM_DIR/android/build-android.sh" arm64-v8a armeabi-v7a x86_64

"$UPSTREAM_DIR/android/gradlew" --project-dir "$UPSTREAM_DIR/android" \
  :app:assembleDebug --console=plain

APK="$UPSTREAM_DIR/android/app/build/outputs/apk/debug/app-debug.apk"
test -s "$APK"
mkdir -p "$OUT_DIR"
cp "$APK" "$OUT_DIR/kdos-debug.apk"

echo "K-DOS Android debug APK: $OUT_DIR/kdos-debug.apk"
