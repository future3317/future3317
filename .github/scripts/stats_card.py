import html
import json
import os
import urllib.request

token = os.environ["GITHUB_TOKEN"]
login = os.environ.get("GITHUB_REPOSITORY_OWNER", "future3317")

query = """
query($login: String!) {
  user(login: $login) {
    name
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes { stargazerCount forkCount }
    }
    contributionsCollection {
      totalCommitContributions
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": login}}).encode(),
    headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=60) as resp:
    payload = json.load(resp)

if "errors" in payload:
    raise RuntimeError(payload["errors"])

u = payload["data"]["user"]
stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
forks = sum(r["forkCount"] for r in u["repositories"]["nodes"])
items = [
    ("Total Stars", stars),
    ("Total Forks", forks),
    ("Commits (this year)", u["contributionsCollection"]["totalCommitContributions"]),
    ("Total PRs", u["pullRequests"]["totalCount"]),
    ("Total Issues", u["issues"]["totalCount"]),
    ("Followers", u["followers"]["totalCount"]),
]

def esc(s):
    return html.escape(str(s))

rows = []
for i, (label, value) in enumerate(items):
    col, row = i % 2, i // 2
    x_label = 32 + col * 240
    x_val = 218 + col * 240
    y = 84 + row * 38
    rows.append(f'<text x="{x_label}" y="{y}" font-size="14" fill="#57606a">{esc(label)}</text>')
    rows.append(f'<text x="{x_val}" y="{y}" font-size="15" font-weight="700" fill="#24292f" text-anchor="end">{value:,}</text>')

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">
  <rect x="0.5" y="0.5" width="494" height="194" rx="6" fill="#ffffff" stroke="#e4e2e2"/>
  <text x="32" y="38" font-size="17" font-weight="600" fill="#0e75b6">{esc(u['name'])}'s GitHub Stats</text>
  <line x1="32" y1="52" x2="463" y2="52" stroke="#eff1f3"/>
  {chr(10).join(rows)}
</svg>
"""

os.makedirs("profile", exist_ok=True)
with open("profile/stats.svg", "w") as f:
    f.write(svg)
print("Generated profile/stats.svg:", items)
