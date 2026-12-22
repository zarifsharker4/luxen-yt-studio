import json, sys
GOLD=[255,214,90]; PINK=[255,170,200]; RED=[235,100,70]; CYAN=[100,205,215]; GREEN=[125,190,95]
LUX={"outfit":"jacket","graphic":"redzip","shirt":[26,26,30],"accent":[20,20,24],"pants":[24,24,28],"hair":[18,16,16],"style":"spiky","shoes":[30,30,34],"plate":{"text":"LUX","broken":True,"color":GOLD}}
def hero(shirt,pants,hair,style,name,col,scale=1.0): return {"outfit":"tee","graphic":"none","shirt":shirt,"pants":pants,"hair":hair,"style":style,"scale":scale,"plate":{"text":name,"color":col}}
MANY=[PINK,RED,CYAN,GREEN,GOLD,[200,120,240]]
cast={
 "lux":LUX,
 "baby_lux":dict(LUX,scale=0.55),
 "aurora":hero([245,150,185],[60,60,95],[235,175,60],"long","AURORA",PINK,0.97),
 "ignis":hero([230,80,50],[50,40,44],[40,25,20],"spiky","IGNIS",RED),
 "ventus":hero([70,200,210],[50,60,85],[210,215,228],"short","VENTUS",CYAN),
 "terra":hero([105,170,85],[85,62,42],[90,60,40],"cap","TERRA",GREEN,1.05),
 "nomen":{"outfit":"hoodie","graphic":"none","shirt":[30,24,40],"pants":[18,16,28],"hair":[10,10,14],"style":"long","skin":[205,195,215],"shoes":[16,14,22],"scale":1.14,"plate":None},
}
def plaza(floor, walls=((235,198,152),(236,168,160),(165,192,232)), extra=None):
    props=[{"type":"townhouse","pos":[0,0,-10.5],"color":list(walls[0])},{"type":"townhouse","pos":[-6.2,0,-9.5],"yaw":0.15,"color":list(walls[1])},
           {"type":"townhouse","pos":[6.2,0,-9.5],"yaw":-0.15,"color":list(walls[2])},{"type":"fountain","pos":[0,0,-6.0]},
           {"type":"tree","pos":[-3.4,0,-5.0]},{"type":"tree","pos":[3.6,0,-4.6]},{"type":"lamp","pos":[-2.5,0,-3.4]},{"type":"lamp","pos":[2.7,0,-3.4]},
           {"type":"bench","pos":[4.0,0,-2.8],"yaw":-0.35},{"type":"plant","pos":[-4.2,0,-2.6]}]
    if extra: props+=extra
    return {"kind":"outdoor","floor":floor,"road":True,"props":props}
DAY=plaza([112,176,96]); SUN=plaza([128,160,92]); NIGHT=plaza([40,46,60],((120,100,120),(110,90,110),(90,100,130)),[{"type":"traffic_light","pos":[-3.9,0,-3.2],"yaw":0.2},{"type":"crate","pos":[3.3,0,-2.2]}])
HQ={"kind":"indoor","wall":[70,88,150],"floor":[170,140,110],"trim":[240,240,245],"props":[{"type":"tv","pos":[0,0,-4.05]},{"type":"shelf","pos":[-3.6,0,-4.0]},{"type":"shelf","pos":[3.6,0,-4.0]},
    {"type":"window","pos":[-6.0,0,-4.05]},{"type":"window","pos":[6.0,0,-4.05]},{"type":"plant","pos":[-2.1,0,-3.6]},{"type":"plant","pos":[2.1,0,-3.6]},{"type":"pillar","pos":[-7.0,0,-3.9]},{"type":"pillar","pos":[7.0,0,-3.9]}]}
def A(who,slot,expr="neutral",pose="stand",**k):
    d={"who":who,"slot":slot,"pose":pose,"expr":expr}; d.update(k); return d
def S(say,bg,cam,actors,light="day",**k):
    d={"say":say,"set":"custom","set_options":bg,"camera":cam,"actors":actors,"light":light}; d.update(k); return d
W=lambda **w: {"wear":w}
NOPLATE=W(plate=None)
shots=[
 S("In this world, everyone is born with a nameplate on their chest.",DAY,"medium",[A("aurora","left","smile"),A("ignis","center","smile"),A("terra","right","smile")]),
 S("It holds their real name, and parents never get to choose it.",DAY,"two_shot",[A("aurora","left","smile"),A("ventus","right","worried",gesture="shrug")]),
 S("Your superpower stays hidden until someone calls you by that name.",DAY,"medium",[A("ventus","center","focus",events=[{"at":"calls","expr":"shock","gesture":"arms_up"}])],flash=None),
 S("Aurora's power woke up first, and she became a hero.",DAY,"medium",[A("aurora","center","happy",gesture="arms_up")],whip=True),
 S("Ignis got fire, Ventus got wind, Terra got earth.",HQ,"wide",[A("ignis","left","grin",gesture="arms_up"),A("ventus","center","grin",gesture="arms_up"),A("terra","right","grin",gesture="arms_up")],"warm",whip=True),
 S("But Lux, her best friend, had no power.",SUN,"two_shot",[A("aurora","left","smile"),A("lux","right","sad")],"sunset"),
 S("Nobody even knew his real name.",SUN,"close",[A("lux","center","worried")],"sunset"),
 {"say":"When he was a baby, he fell out of his crib,","set":"bedroom","camera":"close","actors":[A("baby_lux","bed","smile",pose="sit_up",events=[{"at":"fell","expr":"shock"}])]},
 S("and his nameplate cracked. Two letters broke off: E and N.",SUN,"close",[A("lux","center","shock",events=[{"at":0.01,**W(plate={"text":"LUXEN","color":GOLD})},{"at":"cracked",**W(plate={"text":"LUX","broken":True,"color":GOLD})}])],"sunset",flash="white",shake=True),
 S("So his plate said only L-U-X, and everyone called him Lux.",SUN,"two_shot",[A("lux","left","sad"),A("terra","right","smile",gesture="wave")],"sunset"),
 S("Still, Aurora made him her partner.",DAY,"two_shot",[A("aurora","left","grin",gesture="thumbs"),A("lux","right","smug")]),
 S("Then one night, a dark villain named Nomen appeared.",NIGHT,"wide",[A("nomen","back","angry",gesture="arms_out")],"night",mood="dark",flash="red",shake=True),
 S("He ripped the nameplate off every hero's chest.",NIGHT,"two_shot",[A("nomen","left","angry",gesture="push"),A("ignis","right","shock",events=[{"at":"ripped",**NOPLATE}])],"nightmare",whip=True),
 S("Their powers vanished instantly.",NIGHT,"close",[A("ignis","center","shock",gesture="hands_up",**{"events":[{"at":0.01,**NOPLATE}]})],"nightmare"),
 S("Nomen stuck them on his chest, then hid them under his jacket.",NIGHT,"medium",[A("nomen","center","grin",gesture="arms_up",events=[{"at":0.01,**W(outfit="tee",plate={"many":MANY,"count":6})},{"at":"under","gesture":"crossed",**W(outfit="hoodie",plate=None)}])],"night"),
 S("Ignis fell. Ventus fell. Terra fell.",NIGHT,"wide",[A("ignis","far_left","shock",events=[{"at":0.01,**NOPLATE},{"at":"Ignis","pose":"crouch","expr":"sad"}]),A("ventus","center","shock",events=[{"at":0.01,**NOPLATE},{"at":"Ventus","pose":"crouch","expr":"sad"}]),A("terra","far_right","shock",events=[{"at":0.01,**NOPLATE},{"at":"Terra","pose":"crouch","expr":"sad"}])],"night"),
 S("Even Aurora fell.",NIGHT,"close",[A("aurora","center","shock",events=[{"at":0.01,**NOPLATE},{"at":"fell","pose":"crouch","expr":"sad"}])],"night",flash="red"),
 S("Lux stood alone, with a broken nameplate and no power.",NIGHT,"wide",[A("lux","center","sad"),A("aurora","far_left","sad",pose="crouch",events=[{"at":0.01,**NOPLATE}]),A("ignis","far_right","sad",pose="crouch",events=[{"at":0.01,**NOPLATE}])],"night"),
 S("Nomen laughed, \"You are nothing without a name.\"",NIGHT,"close",[A("nomen","center","grin",gesture="point")],"night",shake=True),
 S("But on the ground, Aurora stared at Lux's cracked plate.",NIGHT,"two_shot",[A("aurora","left","focus",pose="crouch",look="right",events=[{"at":0.01,**NOPLATE}]),A("lux","right","sad")],"night"),
 S("Three letters, and a broken edge.",NIGHT,"close",[A("lux","center","sad")],"night"),
 S("L... U... X... E... N.",NIGHT,{"preset":"medium","push_to":"aurora","push_at":0.6},[A("aurora","center","focus",pose="crouch",events=[{"at":0.01,**NOPLATE},{"at":2.2,"expr":"shock"}])],"night"),
 S("\"LUXEN!\" Aurora screamed.",NIGHT,"close",[A("aurora","center","scream",gesture="arms_up",events=[{"at":0.01,**NOPLATE}])],"night",flash="white",shake=True),
 S("His plate healed and blazed with light. His power had finally woken up.",NIGHT,"medium",[A("lux","center","shock",gesture="arms_out",events=[{"at":0.01,**W(plate={"text":"LUX","broken":True,"color":GOLD})},{"at":"healed,",**W(plate={"text":"LUXEN","color":[255,236,140]})}])],"day",flash="white",shake=True),
 S("Lux grabbed Nomen's jacket, and tore it apart.",NIGHT,"two_shot",[A("lux","left","focus",gesture="push",events=[{"at":0.01,**W(plate={"text":"LUXEN","color":[255,236,140]})}]),A("nomen","right","angry",events=[{"at":"tore","expr":"shock",**W(outfit="tee",plate={"many":MANY,"count":6})}])],"night",flash="white",shake=True),
 S("Underneath, every stolen nameplate.",NIGHT,"close",[A("nomen","center","shock",events=[{"at":0.01,**W(outfit="tee",plate={"many":MANY,"count":6})}])],"night"),
 S("Lux pulled them out, one by one.",NIGHT,"two_shot",[A("lux","left","focus",gesture="push",events=[{"at":0.01,**W(plate={"text":"LUXEN","color":[255,236,140]})}]),A("nomen","right","scream",events=[{"at":0.01,**W(outfit="tee",plate={"many":MANY,"count":6})},{"at":"out,",**W(outfit="tee",plate={"many":MANY,"count":4})},{"at":"one",**W(outfit="tee",plate={"many":MANY,"count":3})},{"at":"by",**W(outfit="tee",plate={"many":MANY,"count":2})},{"at":"one#2",**W(outfit="tee",plate={"many":MANY,"count":1})}])],"night"),
 S("Nomen screamed, then collapsed, unconscious.",NIGHT,"close",[A("nomen","center","scream",events=[{"at":0.01,**W(outfit="tee",plate={"many":MANY,"count":1})},{"at":"then","pose":"crouch","expr":"sleep"}])],"night"),
 S("Before the last plate came free, Nomen crumbled into dust.",NIGHT,"medium",[A("nomen","center","sleep",pose="crouch",events=[{"at":0.01,**W(outfit="tee",plate={"many":MANY,"count":1})},{"at":"crumbled","dust":True}])],"night"),
 S("Every hero got their nameplate, and power, back.",DAY,"wide",[A("aurora","far_left","happy",gesture="arms_up"),A("ignis","left","happy",gesture="arms_up"),A("lux","center","smug"),A("ventus","right","happy",gesture="arms_up"),A("terra","far_right","happy",gesture="arms_up")],"day",flash="white",**{}),
 S("And from that day on, no one called him Lux again.",DAY,"medium",[A("lux","center","smile",events=[{"at":0.01,**W(plate={"text":"LUXEN","color":[255,236,140]})}]),A("aurora","left","happy",gesture="wave"),A("terra","right","happy",gesture="wave")],"day"),
 S("They called him Luxen.",DAY,"close",[A("lux","center","smug",events=[{"at":0.01,**W(plate={"text":"LUXEN","color":[255,236,140]})}])],"day"),
]
for sh in shots:
    for k in ("flash",):
        if sh.get(k) is None: sh.pop(k,None)
story={"title":"In this world, everyone is born with a nameplate","quality":"fast","music":"lullaby","voice_name":"roger",
 "hot_words":["nameplate","name","hidden","Lux","Luxen","Nomen","power","powers","stole","stolen","E","N","LUXEN","Aurora","woken","dust"],
 "cast":cast,"shots":shots}
if len(sys.argv)>1 and not sys.argv[1].startswith('-'): story["target_length"]=float(sys.argv[1])
out = sys.argv[sys.argv.index('-o')+1] if '-o' in sys.argv else "story.json"
json.dump(story,open(out,"w"),indent=1)
words=sum(len(s["say"].split()) for s in shots); print(len(shots),"shots",words,"words ->",out)
