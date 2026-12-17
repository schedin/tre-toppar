"""Simulerar Tre toppar (TriPeaks) med samma regler som index.html.

Spelaren planerar varje svit med djupsökning bland de kort den kan se:
- Dolda kort: bara fria (uppvända) kort är kända. Kort som vänds upp
  under sviten är okända tills de syns, så planen görs om efter varje drag.
- Öppna kort: hela bordet är känt, så sviten planeras fullt ut.
Leken är alltid dold. Ingen ångra-fusk.
"""
import random, sys, json
from collections import Counter

def geo(P):
    cov=[]
    for p in range(P): cov.append([P+2*p,P+1+2*p])
    for k in range(2*P):
        o=k+k//2; cov.append([3*P+o,3*P+1+o])
    for j in range(3*P): cov.append([6*P+j,6*P+1+j])
    for i in range(3*P+1): cov.append([])
    return cov

def adj(a,b):
    d=abs(a%13-b%13); return d==1 or d==12

class Game:
    def __init__(s,P,rng):
        s.P=P; s.cov=geo(P); N=len(s.cov)
        d=list(range(52)); rng.shuffle(d)
        s.tab=d[:N]; s.top=d[N]; s.stock=d[N+1:]
    def is_open(s,tab,i): return tab[i]>=0 and all(tab[j]<0 for j in s.cov[i])

def play(P,open_mode,rng,budget=4000):
    g=Game(P,rng); streaks=[]; streak=0; score=0
    while True:
        v,first=best_chain_real(g,open_mode,budget)
        if first is not None:
            c=g.tab[first]; g.tab[first]=-1; g.top=c; streak+=1; score+=streak
            if first<P: score+=15
            if all(x<0 for x in g.tab):
                score+=30; streaks.append(streak); return streaks,score,True
            continue
        if g.stock:
            if streak: streaks.append(streak)
            streak=0; g.top=g.stock.pop()
        else:
            if streak: streaks.append(streak)
            return streaks,score,False

def best_chain_real(g,open_mode,budget):
    # Sökningen ser bara kort som är synliga (eller allt i öppet läge).
    best=[(-1,0),None]; nodes=[0]; P=g.P; N=len(g.tab)
    def rec(tab,known,top,depth,first,cleared):
        nodes[0]+=1
        val=(depth,cleared)
        if val>best[0]: best[0]=val; best[1]=first
        if nodes[0]>budget: return
        for i in range(N):
            if tab[i]<0 or not known[i] or not g.is_open(tab,i) or not adj(tab[i],top): continue
            t2=tab[:]; t2[i]=-1
            k2=known if open_mode else known[:]
            rec(t2,k2,tab[i],depth+1,i if first is None else first,cleared+(i<P))
    known=[True]*N if open_mode else [g.is_open(g.tab,i) for i in range(N)]
    rec(g.tab[:],known,g.top,0,None,0)
    return best

if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 1000
    out={}
    for P in (3,4):
        for om in (False,True):
            rng=random.Random(1000*P+om)
            allst=Counter(); maxst=Counter(); wins=0; scores=[]; games=[]
            for _ in range(n):
                st,sc,w=play(P,om,rng)
                allst.update(st); maxst[max(st) if st else 0]+=1; wins+=w; scores.append(sc); games.append(st)
            out[f"{P}-{'oppna' if om else 'dolda'}"]=dict(streaks=dict(allst),maxst=dict(maxst),wins=wins,n=n,mean=sum(scores)/n,games=games)
            print(P,'öppna' if om else 'dolda','vinst%',100*wins/n,'snittpoäng',round(sum(scores)/n,1),file=sys.stderr)
    json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else 'resultat.json','w'))
