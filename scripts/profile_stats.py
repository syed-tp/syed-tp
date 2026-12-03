import os, json, urllib.request, datetime, html
from pathlib import Path
login = os.environ["PROFILE_LOGIN"]
query = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){repositories(privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){totalCount} followers{totalCount} contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions}}}}"""
now = datetime.datetime.now(datetime.timezone.utc)
start = now - datetime.timedelta(days=364)
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query":query,"variables":{"login":login,"from":start.isoformat(),"to":now.isoformat()}}).encode(), headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-stats"})
with urllib.request.urlopen(req, timeout=30) as response:
    result=json.load(response)
if result.get("errors"):
    raise RuntimeError("GitHub GraphQL query failed")
u=result["data"]["user"]
c=u["contributionsCollection"]
items=[("Contributions",c["contributionCalendar"]["totalContributions"]),("Commits",c["totalCommitContributions"]),("Pull requests",c["totalPullRequestContributions"]),("Issues",c["totalIssueContributions"]),("Public repositories",u["repositories"]["totalCount"]),("Followers",u["followers"]["totalCount"])]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="250" viewBox="0 0 900 250"><rect width="900" height="250" rx="14" fill="#101827"/><g font-family="system-ui,Segoe UI,sans-serif"><text x="28" y="35" font-size="19" font-weight="600" fill="#e2e8f0">GitHub activity</text><text x="872" y="35" text-anchor="end" font-size="13" fill="#94a3b8">Last 365 days · repository and follower totals are lifetime</text>']
for i,(label,value) in enumerate(items):
    x=28+(i%3)*290
    y=55+(i//3)*94
    svg.append(f'<rect x="{x}" y="{y}" width="264" height="80" rx="8" fill="#192638"/><text x="{x+16}" y="{y+25}" font-size="13" fill="#aabed1">{html.escape(label)}</text><text x="{x+16}" y="{y+61}" font-size="29" font-weight="600" fill="#8cc8e9">{value:,}</text>')
svg.append('</g></svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/github-stats.svg").write_text("".join(svg),encoding="utf-8")
