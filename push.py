import os, json, base64, subprocess, time
R = "https://api.github.com/repos/itscallssh/omarchy-night-train-theme"
def api(method, path, body=None):
    for attempt in range(4):
        cmd = ["curl", "-s", "-X", method, R + path, "-H", "Accept: application/vnd.github+json"]
        if body is not None:
            open("/tmp/body.json", "w").write(json.dumps(body)); cmd += ["--data-binary", "@/tmp/body.json"]
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
        try:
            d = json.loads(out)
            if isinstance(d, dict) and "sha" not in d and "object" not in d and "message" in d:
                print("ERR", path, d["message"]); time.sleep(3); continue
            return d
        except Exception as e:
            print("bad", out[:200]); time.sleep(3)
    raise SystemExit("failed " + path)
files = sorted(p[2:] for p in subprocess.run(["find", ".", "-type", "f"], capture_output=True, text=True).stdout.split())
tree = []
for f in files:
    b = api("POST", "/git/blobs", {"content": base64.b64encode(open(f, "rb").read()).decode(), "encoding": "base64"})
    print(f, b["sha"][:7], flush=True)
    tree.append({"path": f, "mode": "100644", "type": "blob", "sha": b["sha"]})
head = api("GET", "/git/ref/heads/main")["object"]["sha"]
t = api("POST", "/git/trees", {"tree": tree})
c = api("POST", "/git/commits", {"message": os.environ.get("MSG","Keeper"), "tree": t["sha"], "parents": [head]})
r = api("PATCH", "/git/refs/heads/main", {"sha": c["sha"], "force": False})
print("commit", c["sha"], r.get("object", {}).get("sha"))
