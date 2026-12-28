set -eu
hash=ebfd42b196c529c3b692c549585e62cc6e817b5a5aff8375b3724cdfbafa651a
file=data/raw/qwen3.gguf
if ! test -f "$file"; then
token=$(curl -fsS 'https://auth.docker.io/token?service=registry.docker.io&scope=repository:ai/qwen3:pull' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -fsSL -H "Authorization: Bearer $token" "https://registry-1.docker.io/v2/ai/qwen3/blobs/sha256:$hash" -o "$file.part"
echo "$hash  $file.part" | sha256sum -c -
mv "$file.part" "$file"
fi
echo "$hash  $file" | sha256sum -c -
