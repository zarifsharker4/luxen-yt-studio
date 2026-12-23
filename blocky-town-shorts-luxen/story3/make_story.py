import json
lines = [
"In this world, the oldest tree judges every fight.",
"Under its branches, no lie can stand.",
"Whoever fights there must speak only truth.",
"But Lux carried a secret he could not say.",
"The tree's leaves whispered his name.",
"Kids called him the boy under the branches.",
"Tara and Golem tried to help him speak.",
"They practiced words all day and night.",
"But every time Lux tried, the tree shook.",
"Then one night, a dark stranger named Stone attacked the temple.",
"He wanted to cut the tree and steal its power.",
"His axe moved like thunder through the wood.",
"The temple bells rang and the ground shook.",
"People ran as the branches began to fall.",
"Stone laughed and raised his axe again.",
"He said the tree would be his by morning.",
"Tara tried to block him but failed.",
"Golem shouted and charged, but he was thrown back.",
"Stone stood in the middle of the temple ground.",
"He owned the axe and every falling leaf.",
"Lux stood alone. Stone laughed and raised his fist.",
"But when Stone punched, Lux blocked it with one hand.",
"The whole temple went quiet for a moment.",
"Lux punched back, kicked, and knocked Stone across the ground.",
"Stone crashed through a pillar and did not get up.",
"Stone fell to the ground, defeated and still.",
"Lux smiled. His secret was not a lie. It was his truth.",
"Because in this world, the strongest fighters speak from the heart.",
"The tree's leaves turned gold and sang.",
"Tara hugged Lux and thanked him for his courage.",
"Golem lifted him up and shouted his name.",
"From that day, Lux was the hero of the temple.",
"And every leaf in the tree remembered his truth.",
"Lux walked home with a smile and a clear heart.",
"The boy under the branches had become the voice.",
"The oldest tree stood tall and proud.",
"Its roots held the ground for years to come.",
"Children played beneath its shade every day.",
"And Lux returned each week to listen.",
"The temple bells rang with joy every time.",
"Tara and Golem joined him under the branches.",
"The tree's roots held the ground for years to come.",
"Children played beneath its shade every day.",
]
shots=[]
for i,say in enumerate(lines):
    if "Stone attacked" in say:
        shots.append({"say":say,"set":"temple","light":"night","camera":"wide","mood":"dark","flash":"red","shake":True,"actors":[{"who":"stone","slot":"back","expr":"angry","gesture":"arms_out"}]})
    elif "axe moved" in say or "bells rang" in say:
        shots.append({"say":say,"set":"temple","light":"nightmare","camera":"two_shot","whip":True,"actors":[{"who":"stone","slot":"left","expr":"angry","gesture":"push"},{"who":"tara","slot":"right","expr":"shock"}]})
    elif "blocked it" in say:
        shots.append({"say":say,"set":"temple","light":"night","camera":"fight","actors":[{"who":"lux","slot":"fight_left","expr":"focus","gesture":"guard"},{"who":"stone","slot":"fight_right","expr":"angry","gesture":"guard"}],"fight":{"a":"lux","b":"stone","start":"punched","winner":"lux","finish":"knockback","beat":0.55,"winner_moves":["punch","punch","kick"],"loser_moves":["block","dodge","punch"]}})
    elif "punched back" in say:
        shots.append({"say":say,"set":"temple","light":"night","camera":"fight","flash":"white","actors":[{"who":"lux","slot":"fight_left","expr":"focus","gesture":"guard"},{"who":"stone","slot":"fight_right","expr":"angry","gesture":"guard"}],"fight":{"a":"lux","b":"stone","start":"punched","winner":"lux","finish":"fall","beat":0.62,"winner_moves":["punch","kick","punch"],"loser_moves":["block","punch","dodge"]}})
    elif "fell to the ground" in say:
        shots.append({"say":say,"set":"temple","light":"night","camera":"medium","actors":[{"who":"stone","slot":"right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]},{"who":"lux","slot":"left","expr":"smug","gesture":"hands_hips"}]})
    elif "stood alone" in say:
        shots.append({"say":say,"set":"temple","light":"night","camera":"two_shot","actors":[{"who":"lux","slot":"left","expr":"focus","gesture":"guard"},{"who":"stone","slot":"right","expr":"grin","gesture":"point","events":[{"at":"raised","gesture":"windup","expr":"angry"}]}]})
    elif "smiled" in say:
        shots.append({"say":say,"set":"temple","light":"night","camera":"medium","actors":[{"who":"lux","slot":"center","expr":"smug","events":[{"at":"smiled","expr":"smile"},{"at":"truth","gesture":"point_up"}]},{"who":"stone","slot":"far_right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]}]})
    elif "strongest fighters" in say:
        shots.append({"say":say,"set":"temple","light":"day","camera":"wide","flash":"white","actors":[{"who":"tara","slot":"far_left","expr":"happy","gesture":"arms_up"},{"who":"golem","slot":"left","expr":"happy","gesture":"arms_up"},{"who":"lux","slot":"center","expr":"smug","gesture":"hands_hips"},{"who":"stone","slot":"far_right","expr":"sleep","events":[{"at":0.02,"move":"fall"}]}]})
    else:
        if i < 6:
            actors=[{"who":"lux","slot":"center","expr":"sad" if "secret" in say or "shook" in say else "smile"}]
        elif i < 12:
            actors=[{"who":"lux","slot":"left","expr":"focus"},{"who":"tara","slot":"right","expr":"happy"}]
        else:
            actors=[{"who":"lux","slot":"center","expr":"focus"}]
        shots.append({"say":say,"set":"temple","light":"day","camera":"medium","actors":actors})
for sh in shots:
    for k in list(sh.keys()):
        if sh[k] is None: del sh[k]
spec={"title":"In this world, the oldest tree judges every fight","target_seconds":120,"quality":"standard","music":"lullaby","voice_name":"roger","hot_words":["tree","truth","Lux","Stone","blocked","punched","kicked","defeated","strongest","heart"],"cast":{"tara":{"outfit":"tee","graphic":"none","shirt":[120,200,120],"pants":[40,80,40],"hair":[200,120,60],"style":"long","scale":0.97,"plate":{"text":"TARA","color":[180,230,180]}},"golem":{"outfit":"hoodie","graphic":"none","shirt":[100,90,80],"pants":[60,50,40],"hair":[60,50,40],"style":"short","scale":1.1,"plate":{"text":"GOLEM","color":[180,170,160]}},"stone":{"outfit":"hoodie","graphic":"none","shirt":[60,50,40],"pants":[30,25,20],"hair":[20,18,15],"style":"long","skin":[190,180,170],"shoes":[15,12,10],"scale":1.14,"plate":None}},"shots":shots}
json.dump(spec,open("blocky-town-shorts-luxen/story3/story.json","w"),indent=2)
print("written",len(shots))