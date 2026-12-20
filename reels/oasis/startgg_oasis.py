"""Seguimiento en start.gg del torneo de Cinema Oasis. Uso: python startgg_oasis.py listar | <slug-del-torneo>
Escribe reels/oasis/startgg.json (eventos, standings, sets terminados y en curso)."""
import os, sys, json, requests
T = os.environ.get("STARTGG_TOKEN", "").strip()
API = "https://api.start.gg/gql/alpha"
OUT = os.path.join(os.path.dirname(__file__), "startgg.json")


def q(query, **v):
    if not T:
        raise SystemExit("SIN_TOKEN: falta el secreto STARTGG_TOKEN")
    r = requests.post(API, json={"query": query, "variables": v}, headers={"Authorization": f"Bearer {T}"}, timeout=40)
    r.raise_for_status(); j = r.json()
    if j.get("errors"): raise SystemExit("ERROR " + json.dumps(j["errors"])[:400])
    return j["data"]


if sys.argv[1] == "listar":
    d = q("""query($s:String!){user(slug:$s){tournaments(query:{perPage:15,filter:{tournamentView:"admin"}}){nodes{name slug startAt city venueName}}}}""", s="3885b8a5")
    res = d["user"]["tournaments"]["nodes"]
    d2 = q("""query{tournaments(query:{perPage:20,filter:{countryCode:"DO",past:false}}){nodes{name slug startAt city venueName}}}""")
    res += d2["tournaments"]["nodes"]
    d3 = q("""query{tournaments(query:{perPage:20,filter:{countryCode:"DO",past:true}}){nodes{name slug startAt city venueName}}}""")
    res += d3["tournaments"]["nodes"]
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False)[:3000]); sys.exit()

slug = sys.argv[1]
ev = q("""query($s:String!){tournament(slug:$s){name slug startAt numAttendees venueName city
  events{id name slug state numEntrants videogame{name}}}}""", s=slug)["tournament"]
for e in ev["events"]:
    st = q("""query($id:ID!){event(id:$id){standings(query:{perPage:16,page:1}){nodes{placement entrant{name}}}
      sets(perPage:60,page:1,sortType:RECENT){nodes{id fullRoundText round state winnerId completedAt startedAt displayScore
        slots{entrant{id name}}}}}}""", id=e["id"])["event"]
    e["standings"] = st["standings"]["nodes"]; e["sets"] = st["sets"]["nodes"]
json.dump(ev, open(OUT, "w"), ensure_ascii=False, indent=1)
for e in ev["events"]:
    print(e["name"], e["state"], e["numEntrants"], "| sets:", len(e["sets"]))
