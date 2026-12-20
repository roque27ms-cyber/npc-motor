"""Métricas de Instagram de la cobertura de Cinema Oasis (posts, reels e historias de la cola estado/ig_directo/oasis*)."""
import os, json, glob, urllib.request, urllib.parse
T = os.environ['NPC_IG_TOKEN']; IG = '17841462140805075'; API = 'https://graph.facebook.com/v23.0/'
def get(path, **q):
    q['access_token'] = T
    try: return json.load(urllib.request.urlopen(API + path + '?' + urllib.parse.urlencode(q), timeout=30))
    except urllib.error.HTTPError as e: return {'error': e.read().decode()[:300]}
def ins(mid, metricas):
    out = {}
    for m in metricas:
        r = get(f'{mid}/insights', metric=m)
        try:
            x = r['data'][0]; out[m] = x['values'][0]['value'] if x.get('values') else x.get('total_value', {}).get('value')
        except Exception: out[m] = None; out.setdefault('_err', {})[m] = r.get('error', r)
    return out
res = {'cuenta': get(IG, fields='username,followers_count,media_count'), 'items': []}
media = []; r = get(f'{IG}/media', fields='id,permalink,media_type,media_product_type,timestamp,like_count,comments_count,caption', limit=50)
while True:
    media += r.get('data', [])
    if len(media) >= 150 or 'paging' not in r or 'next' not in r['paging']: break
    r = json.load(urllib.request.urlopen(r['paging']['next'], timeout=30))
porlink = {m['permalink'].rstrip('/').split('/')[-1]: m for m in media}
for f in sorted(glob.glob('estado/ig_directo/oasis*.json')):
    d = json.load(open(f)); p = str(d.get('publicado') or ''); it = {'id_cola': os.path.basename(f)[:-5], 'tipo': d.get('tipo'), 'hora': d.get('hora'), 'publicado': p}
    if not p: continue
    if p.startswith('http'):
        m = porlink.get(p.rstrip('/').split('/')[-1])
        if not m and d.get('caption'):
            m = next((x for x in media if (x.get('caption') or '')[:80] == d['caption'][:80]), None)
        if not m: it['nota'] = 'no está en el perfil (archivado o borrado)'; res['items'].append(it); continue
        it.update(media_id=m['id'], likes=m.get('like_count'), comentarios=m.get('comments_count'), timestamp=m['timestamp'])
        it['insights'] = ins(m['id'], ['reach', 'views', 'shares', 'saved', 'total_interactions'] + (['ig_reels_avg_watch_time'] if d.get('tipo') == 'reel' else []))
        it['colaboradores'] = get(f"{m['id']}/collaborators").get('data')
    else:
        it['media_id'] = p; it['insights'] = ins(p, ['reach', 'views', 'replies', 'shares', 'total_interactions', 'navigation'])
    res['items'].append(it)
os.makedirs('reels/oasis', exist_ok=True)
json.dump(res, open('reels/oasis/metricas.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False)[:3000])
