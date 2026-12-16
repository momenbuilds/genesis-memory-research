"""Procedurally generated held-out memory benchmark (independent of LoCoMo)."""
import json, random, hashlib
from pathlib import Path
rng=random.Random(20261216)
people=["Ari","Bea","Cyrus","Dana","Eli"]
items={p:rng.sample(["sneakers","comics","coins","vinyl records","model cars","postcards","jerseys","cameras"],4) for p in people}
places={p:rng.sample(["Lisbon","Osaka","Denver","Cairo","Oslo","Lima","Perth","Kyoto"],4) for p in people}
hobbies={p:rng.sample(["pottery","kayaking","chess","running","painting","climbing","cooking","birdwatching"],5) for p in people}
pets={p:rng.sample(["a dog named Pixel","a cat named Miso","a parrot named Kiwi","a rabbit named Clover"],2) for p in people}
foods={p:rng.sample(["ramen","tamales","falafel","pierogi","paella","dumplings"],3) for p in people}
filler=["The weather was strange today.","Work was busy but fine.","I finished a long book.",
 "We talked about a film.","Traffic was terrible.","I slept badly.","The meeting ran late.",
 "I tried a new cafe.","My neighbour moved out.","I fixed a shelf.","I missed the bus.",
 "The market was crowded.","I called my cousin.","I watched a match.","I cleaned the kitchen."]
convs=[]
for pi,p in enumerate(people):
    turns=[]
    def add(text, spk=None):
        turns.append({"speaker": spk or (p if len(turns)%2==0 else "Sam"),"text":text})
    add("I collect "+", ".join(items[p][:2])+" and also "+items[p][2]+".")
    add("Last year I visited "+places[p][0]+" and "+places[p][1]+".")
    add("My hobbies are "+hobbies[p][0]+", "+hobbies[p][1]+" and "+hobbies[p][2]+".")
    add("I adopted "+pets[p][0]+" and I often cook "+foods[p][0]+".")
    add("I collect "+items[p][3]+" too, and my other hobby is "+hobbies[p][3]+".")
    add("I have been to "+places[p][2]+" and "+places[p][3]+" as well.")
    add("My second pet is "+pets[p][1]+" and I like "+foods[p][1]+" and "+foods[p][2]+".")
    add("One more hobby: "+hobbies[p][4]+".")
    for i in range(180):
        add(rng.choice(filler)+" "+rng.choice(filler))
        if i==30: add("I once thought about visiting "+rng.choice(places[p])+" but cancelled.")
        if i==90: add("I used to collect stamps, but not anymore.")
    qs=[
      (f"What items does {p} collect?", ", ".join(items[p])),
      (f"Which places has {p} visited?", ", ".join(places[p])),
      (f"What hobbies does {p} have?", ", ".join(hobbies[p])),
      (f"What pets does {p} have?", " and ".join(pets[p])),
      (f"What foods does {p} like?", ", ".join(foods[p])),
      (f"How many hobbies does {p} have?", "5"),
      (f"How many pets does {p} have?", "2"),
      (f"What does {p} collect besides {items[p][0]}?", ", ".join(items[p][1:])),
      (f"What is {p}'s first pet called?", pets[p][0].split("named ")[1].strip(".")),
      (f"Which places did {p} visit last year?", ", ".join(places[p])),
    ]
    qa=[{"question":q,"answer":a,"evidence":[],"category":1 if i<6 else 4} for i,(q,a) in enumerate(qs)]
    conv={"sample_id":f"synth-{pi+1}","conversation":{},"qa":qa}
    for s in range(0,(len(turns)+9)//10):
        conv["conversation"][f"session_{s+1}"]=turns[s*10:(s+1)*10]
        conv["conversation"][f"session_{s+1}_date_time"]=f"10:00 am on {(1+s)%28+1} March, 2023"
    convs.append(conv)
out=Path("phase15/data/synth_independent.json"); out.write_text(json.dumps(convs,indent=1))
meta={"purpose":"procedurally generated held-out mechanism test; not a standard benchmark","seed":20261216,"n_conversations":len(convs),"n_questions":sum(len(c['qa']) for c in convs),"sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"status":"frozen before paid evaluation"}
Path("phase15/synth_protocol.json").write_text(json.dumps(meta,indent=1))
print(meta)
