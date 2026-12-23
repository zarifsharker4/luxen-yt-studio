import json
lines = [
"In this town, the rain only falls on secrets.",
"When someone hides a truth, the clouds gather above them.",
"Everyone else walks in dry sunshine.",
"But Lux kept a secret nobody could see.",
"His secret was a promise to protect the weak.",
"The rain followed him everywhere he went.",
"Kids called him the boy with the cloud.",
"Mira and Brak tried to help him hide it.",
"They built a tent, but the rain found the gaps.",
"Even indoors, the drops fell on his shoulders.",
"Then one night, a dark stranger named Kala attacked the festival.",
"She wanted Lux's secret for her own power.",
"Her hands moved like lightning through the crowd.",
"The festival lights flickered and went dark.",
"People ran as the rain turned to ice.",
"Kala laughed and pointed at Lux's cloud.",
"She said she would take his promise by force.",
"Mira tried to block her but failed.",
"Brak shouted and charged, but he was thrown back.",
"Kala stood in the middle of the empty street.",
"She owned the storm and every falling drop.",
"Lux stood alone. Kala laughed and raised her fist.",
"But when Kala punched, Lux blocked it with one hand.",
"The whole festival went quiet for a moment.",
"Lux punched back, kicked, and knocked Kala across the plaza.",
"Kala crashed through a stall and did not get up.",
"Kala fell to the ground, defeated and still.",
"Lux smiled. His secret was not a weakness. It was his strength.",
"Because in this town, the strongest fighters keep their promises.",
"The town cheered and the rain turned to gold.",
"Mira hugged Lux and thanked him for his courage.",
"Brak lifted him up and shouted his name.",
"From that day, Lux was the hero of the festival.",
"And every cloud in town remembered his promise.",
"Lux walked home with a smile and a dry sky.",
"The boy with the cloud had become the sun.",
"Lux walked home under a clear and happy sky.",
"The festival lights glowed brighter than ever before.",
"Mira and Brak smiled as the clouds drifted away.",
"The rain never followed Lux again.",
"But his promise stayed strong in his heart.",
]
shots=[]
for i,say in enumerate(lines):
    if "Kala attacked" in say:
        shots.append({"say":say,"set":"india_festival","light":"night","camera":"wide","mood":"dark","flash":"red","shake":True,"actors":[{"who":"kala","slot":"back","expr":"angry","gesture":"arms_out"}]})
    elif "rain turned" in say or "lights flickered" in say:
        shots.append({"say":say,"set":"india_festival","light":"nightmare","camera":"two_shot","whip":True,"actors":[{"who":"kala","slot":"left","expr":"angry","gesture":"push"},{"who":"mira","slot":"right","expr":"shock"}]})
    elif "blocked it" in say:
        shots.append({"say":say,"set":"india_festival","light":"night","camera":"fight","actors":[{"who":"lux","slot":"fight_left","expr":"focus","gesture":"guard"},{"who":"kala","slot":"fight_right","expr":"angry","gesture":"guard"}],"fight":{"a":"lux","b":"kala","start":"punched","winner":"lux","finish":"knockback","beat":0.55,"winner_moves":["punch","punch","kick"],"loser_moves":["block","dodge","punch"]}})
    elif "punched back" in say:
        shots.append({"say":say,"set":"india_festival","light":"night","camera":"fight","flash":"white","actors":[{"who":"lux","slot":"fight_left","expr":"focus","gesture":"guard"},{"who":"kala","slot":"fight_right","expr":"angry","gesture":"guard"}],"fight":{"a":"lux","b":"kala","start":"punched","winner":"lux","finish":"fall","beat":0.62,"winner_moves":["punch","kick","punch"],"loser_moves":["block","punch","dodge"]}})
    elif "fell to the ground" in say:
        shots.append({"say":say,"set":"india_festival","light":"night","camera":"medium","actors":[{"who":"kala","slot":"right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]},{"who":"lux","slot":"left","expr":"smug","gesture":"hands_hips"}]})
    elif "stood alone" in say:
        shots.append({"say":say,"set":"india_festival","light":"night","camera":"two_shot","actors":[{"who":"lux","slot":"left","expr":"focus","gesture":"guard"},{"who":"kala","slot":"right","expr":"grin","gesture":"point","events":[{"at":"raised","gesture":"windup","expr":"angry"}]}]})
    elif "smiled" in say:
        shots.append({"say":say,"set":"india_festival","light":"night","camera":"medium","actors":[{"who":"lux","slot":"center","expr":"smug","events":[{"at":"smiled","expr":"smile"},{"at":"strength","gesture":"point_up"}]},{"who":"kala","slot":"far_right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]}]})
    elif "strongest fighters" in say:
        shots.append({"say":say,"set":"india_festival","light":"day","camera":"wide","flash":"white","actors":[{"who":"mira","slot":"far_left","expr":"happy","gesture":"arms_up"},{"who":"brak","slot":"left","expr":"happy","gesture":"arms_up"},{"who":"lux","slot":"center","expr":"smug","gesture":"hands_hips"},{"who":"kala","slot":"far_right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]}]})
    else:
        if i < 6:
            actors=[{"who":"lux","slot":"center","expr":"sad" if "secret" in say or "cloud" in say else "smile"}]
        elif i < 12:
            actors=[{"who":"lux","slot":"left","expr":"focus"},{"who":"mira","slot":"right","expr":"happy"}]
        else:
            actors=[{"who":"lux","slot":"center","expr":"focus"}]
        shots.append({"say":say,"set":"india_festival","light":"day","camera":"medium","actors":actors})
for sh in shots:
    for k in list(sh.keys()):
        if sh[k] is None: del sh[k]
spec={"title":"In this town, the rain only falls on secrets","target_seconds":120,"quality":"standard","music":"lullaby","voice_name":"roger","hot_words":["rain","secrets","Lux","Kala","blocked","punched","kicked","defeated","strongest","promise"],"cast":{"mira":{"outfit":"tee","graphic":"none","shirt":[245,150,185],"pants":[60,60,95],"hair":[235,175,60],"style":"long","scale":0.97,"plate":{"text":"MIRA","color":[255,170,200]}},"brak":{"outfit":"tee","graphic":"none","shirt":[80,80,100],"pants":[50,50,70],"hair":[40,40,50],"style":"short","scale":1.05,"plate":{"text":"BRAK","color":[180,180,200]}},"kala":{"outfit":"hoodie","graphic":"none","shirt":[20,40,80],"pants":[10,20,40],"hair":[100,0,100],"style":"long","skin":[180,170,190],"shoes":[10,10,20],"scale":1.12,"plate":None}},"shots":shots}
json.dump(spec,open("blocky-town-shorts-luxen/story2/story.json","w"),indent=2)
print("written",len(shots))