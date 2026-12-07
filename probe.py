import os, requests

HOST = "https://dmn-corp.cloud"
PUBLIC_URL = "https://dmn-corp.cloud/apps/<id-copié-depuis-domino>"
INTERNAL_URL = "https://dmn-corp.cloud/apps-internal/7jghjg7f20r2"
PAT = os.environ.get("DOMINO_TOKEN", "")

try:
    LOCAL = requests.get("http://localhost:8899/access-token", timeout=5).text.strip()
except Exception:
    LOCAL = ""

def test(label, url, token):
    h = {"Authorization": f"Bearer {token}"} if token else {}
    r = requests.get(url, headers=h, allow_redirects=False, timeout=30)
    print(f"{label:34} {r.status_code}  {r.headers.get('content-type', '')[:24]:24} "
          f"redirige vers: {r.headers.get('location', '-')[:50]:50} {r.text[:30]!r}")

print("--- 1. Les jetons sont-ils valides pour l'API Domino ?")
test("API Domino, jeton local", f"{HOST}/v4/users/self", LOCAL)
test("API Domino, jeton personnel", f"{HOST}/v4/users/self", PAT)

print("--- 2. L'app accepte-t-elle ces jetons ?")
Q = "/base.json?sql=select+1+as+test&_shape=array"
for nom, base in [("publique", PUBLIC_URL), ("interne", INTERNAL_URL)]:
    test(f"URL {nom}, sans jeton", base + Q, "")
    test(f"URL {nom}, jeton local", base + Q, LOCAL)
    test(f"URL {nom}, jeton personnel", base + Q, PAT)

# export DOMINO_TOKEN
# python3 -c "import os,base64,json,time;p=os.environ['DOMINO_TOKEN'].split('.')[1];d=json.loads(base64.urlsafe_b64decode(p+'='*(-len(p)%4)));print('iss:',d.get('iss'),'| azp:',d.get('azp'),'| secondes restantes:',int(d['exp']-time.time()))"
