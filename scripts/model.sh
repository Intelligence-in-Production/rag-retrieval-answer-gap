set -eu
hash=$(cat scripts/model.sha256)
file=data/raw/qwen3.gguf
if ! test -f "$file"; then
token=$(curl -fsS 'https://auth.docker.io/token?service=registry.docker.io&scope=repository:ai/qwen3:pull' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -fsSL -H "Authorization: Bearer $token" "https://registry-1.docker.io/v2/ai/qwen3/blobs/sha256:$hash" -o "$file.part"
echo "$hash  $file.part" | sha256sum -c -
mv "$file.part" "$file"
fi
echo "$hash  $file" | sha256sum -c -
