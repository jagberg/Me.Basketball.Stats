"""Is the followed player really in this film? Wraps the pinned link step, changes no link.

With #42 absent the pinned route trains its appearance model on whoever looks closest, then
follows several people in short bursts. A real player is followed in long unbroken stretches."""
import html,json
from pathlib import Path
import ruzzty_link

GAP,LONG,SHARE=3,15,.5   # seconds, linked seconds, minimum share of links inside long stretches
STATS=dict.fromkeys('official_minutes total_distance_m live_speed_m_s offensive_minutes defensive_minutes possessions '
    'touches personal_fouls plus_minus official_points official_attempts OREB DREB TOV AST STL BLK '
    'unknown_fg_value observed_points'.split())
STATS.update({k:dict(made=None,attempts=None,fraction=None)for k in ('FG','FT','3PT')})


class NotConfirmed(Exception):pass


def share(times):
    runs=[]
    for t in sorted(times):
        if runs and t-runs[-1][-1]<=GAP:runs[-1].append(t)
        else:runs.append([t])
    return sum(len(r)for r in runs if len(r)>=LONG)/max(1,len(times)),len(runs)


def install():
    link=ruzzty_link.run
    def run(path):
        link(path)
        times=[r['t']for r in json.loads(path.with_suffix('.linked.json').read_text())]
        value,runs=share(times)
        note=dict(confirmed=value>=SHARE,long_share=round(value,4),links=len(times),stretches=runs,
                  gap_s=GAP,long_s=LONG,minimum=SHARE)
        path.with_suffix('.presence.json').write_text(json.dumps(note)+'\n')
        print('Presence',note,flush=True)
        if not note['confirmed']:raise NotConfirmed(note)
    ruzzty_link.run=run


def verdict(folder):
    p=folder/'proxy.presence.json'
    return json.loads(p.read_text())if p.exists()else None


def report(film,folder,note):
    """Finish cleanly with nothing credited. Null means unknown, never zero."""
    data=dict(video=str(film),team='Ruzzty Old Boys',number=42,status='player_not_confirmed',presence=note,
              events=[],credited=0,positions=[],stats=STATS,box_score=None)
    text=('Ruzzty #42 could not be confirmed in this recording, so nothing was recorded for them. '
          'Every stat is unknown, not zero. This can also happen if they played in a different kit.')
    for name,body in (('analysis.json',json.dumps(data,allow_nan=False,indent=1)+'\n'),
        ('index.html',f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
         f'<title>Player not confirmed</title><h1>Player not confirmed</h1><p>{text}</p><p>{html.escape(film.name)}</p>\n')):
        with (folder/name).open('x')as f:f.write(body)
    print('Player not confirmed. Verified exports',folder/'analysis.json',flush=True)


def demo():
    assert share([])==(0,0)
    assert share(range(15))==(1,1)and share(range(14))==(0,1)
    assert share([*range(0,45,3)])==(1,1)and share([*range(0,60,4)])==(0,15)
    assert share([*range(20),100,200,300,400,500])==(.8,6)
    print('ok')
