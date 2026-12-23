import json
lines = [
"In this world, every door remembers who knocked last.",
"When you knock, the door shows your face and your name.",
"Strong doors open wide. Weak doors stay shut.",
"But Lux had no door that knew his name.",
"Kids laughed and called him the doorless boy.",
"A boy with no door cannot enter any house.",
"Every morning he walked past a hundred doors.",
"Each one stayed closed when he touched it.",
"His friends Mira and Brak had strong doors.",
"Their doors opened with a happy click.",
"Lux tried every trick he could think of.",
"He knocked soft, he knocked loud, he waited.",
"Nothing happened. The doors stayed dark and cold.",
"Then one night, a dark stranger named Vex attacked the plaza.",
"He ripped the doors off every home in the block.",
"Their homes vanished and the people cried out.",
"Windows broke and the street went dark.",
"Vex laughed as the doors fell like leaves.",
"Nobody could stop him. He was too strong.",
"His hands moved like hammers on wood.",
"The town guards ran away in fear.",
"Even the strongest fighters fell to their knees.",
"Mira tried to block him but failed.",
"Brak shouted and charged, but he was thrown back.",
"Vex stood in the middle of the empty street.",
"He owned the night and every broken door.",
"Lux stood alone. Vex laughed and raised his fist.",
"But when Vex punched, Lux blocked it with one hand.",
"The whole street went quiet for a moment.",
"Lux punched back, kicked, and knocked Vex across the plaza.",
"Vex crashed through a wall and did not get up.",
"Vex fell to the ground, defeated and still.",
"Lux smiled. His door was not missing. It was inside him.",
"Because in this world, the strongest fighters do not need a door.",
"The town cheered and the doors slowly came back.",
"Mira hugged Lux and thanked him for his courage.",
"Brak lifted him up and shouted his name.",
"From that day, Lux was the hero of the block.",
"And every door in town remembered his name.",
"Lux walked home with a smile and a new door.",
"The doorless boy had become the door king.",
]
shots=[]
for i,say in enumerate(lines):
    if "Vex punched" in say or "Vex attacked" in say:
        shots.append({"say":say,"set":"city","light":"night" if "night" in say or "attacked" in say else "day","camera":"wide","mood":"dark" if "attacked" in say else None,"flash":"red" if "attacked" in say else None,"shake":True if "attacked" in say else None,"actors":[{"who":"vex","slot":"back","expr":"angry","gesture":"arms_out"}]})
    elif "ripped the doors" in say:
        shots.append({"say":say,"set":"city","light":"nightmare","camera":"two_shot","whip":True,"actors":[{"who":"vex","slot":"left","expr":"angry","gesture":"push"},{"who":"mira","slot":"right","expr":"shock","events":[{"at":"ripped","wear":{"plate":None}}]}]})
    elif "blocked it" in say:
        shots.append({"say":say,"set":"city","light":"night","camera":"fight","actors":[{"who":"lux","slot":"fight_left","expr":"focus","gesture":"guard"},{"who":"vex","slot":"fight_right","expr":"angry","gesture":"guard"}],"fight":{"a":"lux","b":"vex","start":"punched","winner":"lux","finish":"knockback","beat":0.55,"winner_moves":["punch","punch","kick"],"loser_moves":["block","dodge","punch"]}})
    elif "punched back" in say:
        shots.append({"say":say,"set":"city","light":"night","camera":"fight","flash":"white","actors":[{"who":"lux","slot":"fight_left","expr":"focus","gesture":"guard"},{"who":"vex","slot":"fight_right","expr":"angry","gesture":"guard"}],"fight":{"a":"lux","b":"vex","start":"punched","winner":"lux","finish":"fall","beat":0.62,"winner_moves":["punch","kick","punch"],"loser_moves":["block","punch","dodge"]}})
    elif "fell to the ground" in say:
        shots.append({"say":say,"set":"city","light":"night","camera":"medium","actors":[{"who":"vex","slot":"right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]},{"who":"lux","slot":"left","expr":"smug","gesture":"hands_hips"}]})
    elif "stood alone" in say:
        shots.append({"say":say,"set":"city","light":"night","camera":"two_shot","actors":[{"who":"lux","slot":"left","expr":"focus","gesture":"guard"},{"who":"vex","slot":"right","expr":"grin","gesture":"point","events":[{"at":"raised","gesture":"windup","expr":"angry"}]}]})
    elif "smiled" in say:
        shots.append({"say":say,"set":"city","light":"night","camera":"medium","actors":[{"who":"lux","slot":"center","expr":"smug","events":[{"at":"smiled","expr":"smile"},{"at":"inside","gesture":"point_up"}]},{"who":"vex","slot":"far_right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]}]})
    elif "strongest fighters" in say:
        shots.append({"say":say,"set":"city","light":"day","camera":"wide","flash":"white","actors":[{"who":"mira","slot":"far_left","expr":"happy","gesture":"arms_up"},{"who":"brak","slot":"left","expr":"happy","gesture":"arms_up"},{"who":"lux","slot":"center","expr":"smug","gesture":"hands_hips"},{"who":"vex","slot":"far_right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]}]})
    else:
        # narration shots: lux center or side chars
        if i < 6:
            actors=[{"who":"lux","slot":"center","expr":"sad" if "no door" in say or "cannot" in say else "smile"}]
        elif i < 12:
            actors=[{"who":"lux","slot":"left","expr":"focus"},{"who":"mira","slot":"right","expr":"happy"}]
        else:
            actors=[{"who":"lux","slot":"center","expr":"focus"}]
        shots.append({"say":say,"set":"city","light":"day","camera":"medium","actors":actors})
# remove None keys
for sh in shots:
    for k in list(sh.keys()):
        if sh[k] is None: del sh[k]
spec={"title":"In this world, every door remembers who knocked last","target_seconds":120,"quality":"standard","music":"lullaby","voice_name":"roger","hot_words":["door","knocked","name","Lux","Vex","blocked","punched","kicked","defeated","strongest"],"cast":{"mira":{"outfit":"tee","graphic":"none","shirt":[245,150,185],"pants":[60,60,95],"hair":[235,175,60],"style":"long","scale":0.97,"plate":{"text":"MIRA","color":[255,170,200]}},"brak":{"outfit":"tee","graphic":"none","shirt":[80,80,100],"pants":[50,50,70],"hair":[40,40,50],"style":"short","scale":1.05,"plate":{"text":"BRAK","color":[180,180,200]}},"vex":{"outfit":"hoodie","graphic":"none","shirt":[30,24,40],"pants":[18,16,28],"hair":[10,10,14],"style":"long","skin":[205,195,215],"shoes":[16,14,22],"scale":1.14,"plate":None}},"shots":shots}
json.dump(spec,open("blocky-town-shorts-luxen/story1/story.json","w"),indent=2)
print("written",len(shots))