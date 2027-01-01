import sys;sys.path.insert(0,'/home/claude/m')
from sdf import *
def bones(tail=None,ears=None,arm=(.25,.66,0),leg=(.13,.3,0),head=(0,.80,0)):
    b=[('root',-1,(0,0,0)),('body',0,(0,.36,0)),('head',1,head)]
    for s,S in(('L',1),('R',-1)):
        b+=[('arm_'+s,1,(arm[0]*S,arm[1],arm[2])),('leg_'+s,0,(leg[0]*S,leg[1],leg[2]))]
    if tail:b+=[('tail1',1,tail[0]),('tail2',len(b),tail[1])]
    if ears:
        for s,S in(('L',1),('R',-1)):b+=[('ear_'+s,2,(ears[0]*S,ears[1],ears[2]))]
    return b
def limbs(M,skin,foot=None,leg=.1,hand=.088,arm=.072,footr=(.115,.07,.165),hands=None):
    M.both(lambda S:cap((.13*S,.30,0),(.145*S,.09,.01),leg),skin,'leg_',.06)
    M.both(lambda S:ell((.15*S,.06,.06),footr,rot(0,.18*S,0)),foot or skin,'leg_',.05 if not foot else .012,0 if foot else 1)
    M.both(lambda S:cap((.23*S,.67,0),(.43*S,.43,.05),arm*1.1,arm),skin,'arm_',.06)
    M.both(lambda S:union(ell((.45*S,.395,.06),(hand,hand*1.05,hand*.85)),cap((.42*S,.40,.10),(.385*S,.385,.145),.034),k=.04),hands or skin,'arm_',.04)
def otter(name,fur='#a3653a',light='#fbead2',coat='#ffcb2b',trim='#e79a00',scarf='#e23b32',old=False):
    M=Model(name)
    M.add(ell((0,.52,0),(.25,.33,.22)),fur,'body')
    limbs(M,fur,None)
    M.add(ell((0,1.10,0),(.385,.30,.345)),fur,'head',.06)
    M.add(ell((0,1.0,.05),(.415,.225,.32)),fur,'head',.1)
    M.both(lambda S:ell((.075*S,1.01,.335),(.125,.088,.095)),light,'head',.045)
    M.add(ell((0,.945,.29),(.085,.06,.09)),light,'head',.05)
    M.add(ell((0,1.065,.415),(.062,.042,.038)),'#3a2226','head',.012,0,'nose')
    M.both(lambda S:cut(ell((.355*S,1.235,-.05),(.068,.07,.045)),ell((.365*S,1.238,-.005),(.034,.036,.03)),.02),fur,'ear_',.03)
    M.add(chain([(0,.34,-.17),(0,.17,-.42),(0,.13,-.66)],[.13,.105,.085]),fur,'tail1',.06)
    M.add(chain([(0,.13,-.66),(0,.17,-.86),(0,.25,-1.02)],[.085,.065,.035]),fur,'tail2',.05)
    M.paint(ell((0,.95,.25),(.36,.17,.26)),light,.03,a=.95);
    M.both(lambda S:ell((.15*S,1.3,.28),(.055,.022,.03),rot(0,0,.06*S)),'#6a3b20' if not old else '#f4f1ea','head',.02)
    if old:
        M.add(union(ell((0,.90,.31),(.17,.12,.09)),ell((0,.80,.28),(.1,.11,.07)),k=.05),'#f4f1ea','head',.03)
        M.both(lambda S:ell((.11*S,.965,.40),(.10,.035,.04),rot(0,0,-.3*S)),'#ffffff','head',.02)
    # coat
    body=lambda p:smin(cap((0,.68,0),(0,.30,0),.245,.345)(p),ell((0,.66,0),(.285,.16,.25))(p),.05)
    c=inter(body,half(1,.215,-1),.025);M.add(c,coat,'body',.008,.05,'coat')
    M.add(tor((0,.235,0),.315,.022),trim,'body',.006,.1)
    M.both(lambda S:cap((.22*S,.675,0),(.385*S,.485,.04),.105,.112),coat,'arm_',.03,.05,'coat')
    M.both(lambda S:tor((.382*S,.488,.04),.088,.026,rot(.12,0,.72*S)),trim,'arm_',.006,.1)
    for y in(.62,.48,.34):M.add(ell((0,y,.262+(.62-y)*.29),(.03,.03,.018)),'#2c64d8' if not old else '#f3c33c','body',.004,0)
    M.add(box((0,.43,.30),(.005,.2,.03),.004,rot(-.27,0,0)),trim,'body',.004,0)
    M.both(lambda S:cut(box((.165*S,.40,.25),(.06,.052,.03),.016,rot(-.27,.5*S,0)),box((.165*S,.43,.28),(.05,.004,.03),.003,rot(-.27,.5*S,0)),.004),coat,'body',.006,.1)
    if scarf:
        M.add(tor((0,.80,0),.215,.064,sy=1.05),scarf,'body',.008,.7,'scarf')
        M.add(ell((.10,.775,.235),(.055,.05,.045)),scarf,'body',.012,.7,'scarf')
        M.add(chain([(.11,.76,.25),(.145,.63,.285),(.15,.55,.315)],[.035,.048,.05]),scarf,'body',.012,.7,'scarf')
        M.paint(lambda p:np.abs(((np.arctan2(p[...,0],p[...,2])*1.9)%1)-.5)*.2-.022,'#ffffff',.006,['scarf'],.85)
    return M,bones(((0,.34,-.17),(0,.13,-.66)),(.33,1.22,-.05))
def owl(name):
    p='#5b4fc0';M=Model(name)
    M.add(ell((0,.60,0),(.34,.44,.30)),p,'body');M.add(ell((0,1.05,.0),(.40,.34,.335)),p,'head',.12)
    M.both(lambda S:ell((.15*S,1.08,.20),(.19,.195,.16)),'#fff1dc','head',.02,.5,'disc')
    M.add(ell((0,.98,.25),(.10,.09,.1)),'#fff1dc','head',.05,.5,'disc')
    M.paint(lambda q:-(np.minimum(ell((.15,1.08,.20),(.165,.17,.3))(q),ell((-.15,1.08,.20),(.165,.17,.3))(q))),'#e9c9a6',.02,['disc'],.8)
    M.add(union(cap((0,1.035,.36),(0,.965,.415),.045,.022),k=.02),'#ffa01f','head',.012,0)
    M.both(lambda S:chain([(.24*S,1.28,.02),(.33*S,1.42,.0),(.40*S,1.52,-.03)],[.1,.065,.02]),'#463ba3','ear_',.07)
    M.both(lambda S:ell((.36*S,.60,-.01),(.07,.27,.17),rot(.08,0,.34*S)),'#463ba3','arm_',.035,1,'wing')
    M.both(lambda S:ell((.415*S,.40,-.04),(.05,.15,.11),rot(.15,0,.42*S)),'#3a3090','arm_',.03,1,'wing')
    M.paint(ell((0,.52,.24),(.235,.30,.22)),'#e6defc',.02,['b']) ;M.parts[0]['id']='b'
    def chev(q):
        x=np.abs(((q[...,0]+.5*((np.floor(q[...,1]/.085))%2)*.11)/.11)%1-.5)*.11;y=(q[...,1]%.085)
        return np.maximum(np.abs(y-.05+x*.75)-.011,ell((0,.52,.24),(.20,.26,.25))(q))
    M.paint(chev,'#9a8be0',.006,['b'],.9)
    for a in(-.05,0,.05):M.both(lambda S,a=a:cap((.13*S+a,.045,.02),(.135*S+a*1.5,.032,.17),.036,.026),'#ff9a1f','leg_',.02,0)
    M.both(lambda S:cap((.13*S,.2,0),(.13*S,.05,.02),.06,.045),'#ff9a1f','leg_',.03,0)
    M.add(ell((0,.24,-.30),(.13,.05,.16),rot(.5,0,0)),'#463ba3','body',.05)
    # goggles on forehead
    g=rot(-.95,0,0)
    M.both(lambda S:tor((.13*S,1.315,.245),.088,.03,rot(.95,.0,0)),'#ff5d86','head',.006,0)
    M.both(lambda S:ell((.13*S,1.315,.245),(.082,.02,.082),rot(.95,0,0)),'#8fe9ff','head',.002,0)
    M.add(cap((-.04,1.33,.265),(.04,1.33,.265),.02),'#ff5d86','head',.01,0)
    M.add(shell(inter(ell((0,1.05,0),(.415,.355,.35)),lambda q:np.abs(q[...,1]-1.235-q[...,2]*.25)-.022,.004),.006),'#7a2f55','head',.004,0)
    # satchel
    M.add(box((.30,.40,.20),(.11,.085,.05),.03,rot(0,.75,0)),'#18b39b','body',.006,.1);M.add(box((.308,.44,.215),(.115,.05,.055),.025,rot(0,.75,0)),'#0f8f7c','body',.004,.1)
    M.add(ell((.345,.405,.255),(.02,.02,.02)),'#ffd45a','body',.003,0)
    s=ell((0,.60,0),(.355,.455,.315));M.add(inter(shell(s,.008),lambda q:np.abs(q[...,0]*.80+(q[...,1]-.62)*.95)-.022,.004),'#0f8f7c','body',.004,0)
    return M,bones(None,(.27,1.33,0),arm=(.30,.80,0),leg=(.13,.2,0),head=(0,.86,0))
def turtle(name):
    g='#8ed26a';M=Model(name);M.fur=.28
    M.add(ell((0,.50,.03),(.265,.31,.215)),g,'body',fur=.2);limbs(M,g,None,leg=.112,hand=.098,arm=.084,footr=(.128,.078,.155))
    for q in M.parts:q['fur']=.2
    M.add(ell((0,1.13,.02),(.415,.365,.365)),g,'head',.07,.2);M.add(ell((0,1.0,.10),(.40,.22,.315)),g,'head',.10,.2)
    M.both(lambda S:ell((.21*S,.985,.20),(.155,.125,.15)),g,'head',.07,.2)
    M.add(ell((0,1.015,.325),(.145,.085,.11)),'#a9df80','head',.06,.2)
    M.both(lambda S:ell((.036*S,1.065,.435),(.011,.008,.012)),'#3f7d3a','head',.004,0)
    sh=ell((0,.56,-.10),(.385,.415,.31));
    def hexes(q):
        u=q[...,0]/.20;v=(q[...,1]-.56)/.20
        def hx(x,y):
            ax=np.mod(x,1)-.5;ay=np.mod(y,1.7320508)-.8660254;bx=np.mod(x-.5,1)-.5;by=np.mod(y-.8660254,1.7320508)-.8660254
            w=(ax*ax+ay*ay)<(bx*bx+by*by);gx=np.where(w,ax,bx);gy=np.where(w,ay,by);return .5-np.maximum(np.abs(gx),np.abs(gx)*.5+np.abs(gy)*.8660254)
        return (hx(u,v)-.06)*.20
    bump=lambda p:sh(p)-np.clip(hexes(p),0,.055)*.42
    M.add(inter(bump,half(2,-.06,1),.05),'#d9622f','body',.012,.15,'shell')
    M.add(tor((0,.56,-.06),.385,.052,rot(1.5708,0,0),sz=1.07),'#ffd98a','body',.012,.15)
    M.paint(hexes,'#8a3517',.008,['shell']);M.paint(lambda q:.034-hexes(q),'#ff9552',.02,['shell'],.9);M.paint(lambda q:.062-hexes(q),'#ffc07a',.02,['shell'],.7)
    M.paint(ell((0,.45,.25),(.205,.27,.12)),'#fff2c2',.014);M.paint(lambda q:np.maximum(np.abs((q[...,1]%.105)-.05)-.006,ell((0,.45,.25),(.17,.24,.12))(q)),'#e8cf8a',.006)
    M.paint(ell((0,.97,.32),(.25,.10,.16)),'#d3f0a4',.05,a=.85)
    for x,y,z,r in((.2,1.44,.06,.05),(-.15,1.46,.03,.04),(.04,1.49,-.1,.06),(-.28,1.34,-.1,.05),(.31,1.3,-.14,.05),(-.05,1.38,-.28,.06),(.38,.52,.0,.03),(-.4,.48,.02,.025)):M.paint(ell((x,y,z),(r,r*1.2,r)),'#5fae4c',.014)
    # cap with a little lamp
    M.add(inter(shell(ell((0,1.13,.02),(.43,.38,.38)),.013),lambda q:np.abs(q[...,1]-1.325-q[...,2]*.10)-.032,.006),'#2f74e6','head',.004,0)
    M.add(cap((0,1.375,.325),(0,1.392,.395),.06,.056),'#47505e','head',.008,0);M.add(tor((0,1.393,.402),.05,.012,rot(1.35,0,0)),'#c9d2dc','head',.003,0);M.add(ell((0,1.393,.405),(.045,.045,.02),rot(-.2,0,0)),'#fff7c9','head',.002,0)
    M.add(tor((0,.795,.02),.215,.055),'#ff6a5a','body',.008,.45,'scarf');M.add(union(ell((-.09,.735,.25),(.075,.058,.032),rot(0,0,.9)),ell((.0,.768,.262),(.037,.037,.037)),k=.02),'#ff6a5a','body',.01,.45,'scarf')
    M.paint(lambda q:np.sqrt(((np.mod(q/.075,1)-.5)**2).sum(-1))*.075-.013,'#ffffff',.004,['scarf'],.9)
    M.add(cap((0,.20,-.24),(0,.12,-.42),.062,.015),g,'tail1',.04,.2)
    return M,bones(((0,.20,-.24),(0,.14,-.36)),None)
def pelican(name):
    w='#fbfaf6';M=Model(name)
    M.add(ell((0,.54,-.02),(.30,.36,.29)),w,'body');M.add(chain([(0,.75,-.02),(0,.93,-.03),(0,1.08,.0)],[.17,.13,.15]),w,'head',.1)
    M.add(ell((0,1.16,.02),(.27,.25,.26)),w,'head',.08)
    M.add(chain([(0,1.12,.22),(0,1.085,.46),(0,1.06,.66)],[.085,.07,.045]),'#ffb52e','head',.02,0,'beak')
    M.add(chain([(0,1.0,.20),(0,.97,.40),(0,1.02,.60)],[.095,.115,.035]),'#ff8b3d','head',.02,0,'pouch')
    M.add(ell((0,1.05,.70),(.03,.045,.03)),'#f2671f','head',.02,0)
    M.both(lambda S:ell((.325*S,.56,-.04),(.065,.25,.17),rot(.12,0,.30*S)),'#e6edf5','arm_',.03,1);M.both(lambda S:ell((.385*S,.37,-.08),(.045,.14,.11),rot(.2,0,.36*S)),'#4f5f78','arm_',.03,1)
    for a in(-.055,0,.055):M.both(lambda S,a=a:cap((.12*S,.04,.0),(.125*S+a*1.6,.03,.19),.03,.024),'#ff9a2e','leg_',.045,0)
    M.both(lambda S:cap((.12*S,.24,0),(.12*S,.05,0),.045,.036),'#ff9a2e','leg_',.03,0)
    for x in(-.07,0,.07):M.add(chain([(x*.5,.50,-.27),(x,.42,-.42)],[.07,.04]),w,'tail1',.04)
    M.add(inter(ell((0,1.34,-.02),(.245,.13,.235)),half(1,1.31,-1),.01),'#2361c9','head',.008,.3,'cap');M.add(tor((0,1.315,-.02),.225,.026),'#163f8c','head',.005,0)
    M.add(inter(ell((0,1.30,.20),(.17,.026,.12),rot(.05,0,0)),half(2,.12,-1),.01),'#163f8c','head',.006,0);M.add(ell((0,1.37,.195),(.035,.035,.02)),'#ffd45a','head',.003,0)
    M.add(box((-.31,.36,.13),(.13,.10,.055),.03,rot(0,-.75,0)),'#9a5f2e','body',.006,.3);M.add(box((-.318,.405,.14),(.135,.06,.062),.025,rot(0,-.75,0)),'#7a4620','body',.004,.3);M.add(ell((-.362,.355,.19),(.02,.02,.02)),'#ffd45a','body',.003,0)
    s=ell((0,.56,-.01),(.318,.385,.305));M.add(inter(shell(s,.008),lambda q:np.abs(-q[...,0]*.80+(q[...,1]-.60)*.95)-.022,.004),'#7a4620','body',.004,0)
    M.paint(ell((0,1.18,.25),(.2,.1,.08)),'#ffe3ea',.05,a=.4)
    return M,bones(((0,.5,-.25),(0,.45,-.35)),None,arm=(.28,.76,0),leg=(.12,.24,0),head=(0,.82,0))
def goat(name):
    c='#f3e6d2';M=Model(name)
    M.add(ell((0,.52,0),(.27,.34,.24)),c,'body');limbs(M,c,'#6d5646',hands='#6d5646',footr=(.1,.065,.13))
    M.add(ell((0,1.11,-.01),(.345,.335,.315)),c,'head',.06);M.add(ell((0,1.0,.20),(.20,.165,.20)),'#fff6e8','head',.09)
    M.add(ell((0,1.05,.385),(.055,.032,.025)),'#d98a7f','head',.02,0)
    M.both(lambda S:cut(ell((.43*S,1.10,-.02),(.18,.075,.05),rot(0,0,-.55*S)),ell((.45*S,1.08,.03),(.12,.04,.03),rot(0,0,-.55*S)),.02),c,'ear_',.04);M.both(lambda S:ell((.44*S,1.095,.0),(.12,.04,.025),rot(0,0,-.55*S)),'#f0b6a6','ear_',.01)
    M.both(lambda S:chain([(.15*S,1.40,-.02),(.22*S,1.53,-.08),(.33*S,1.55,-.16),(.39*S,1.45,-.18),(.35*S,1.37,-.14)],[.06,.052,.043,.032,.02]),'#b28a58','head',.02,.1,'horn')
    M.paint(lambda q:np.abs(((q[...,0]**2+(q[...,1]*1.0)**2)**.5*18)%1-.5)*.05-.006,'#8a6538',.004,['horn'],.8)
    M.add(chain([(0,.88,.24),(0,.77,.25),(0,.68,.23)],[.085,.06,.015]),'#ffffff','head',.04)
    for x,y,z,r in((0,1.42,.14,.09),(.1,1.40,.12,.08),(-.1,1.40,.12,.08),(.05,1.45,.02,.09),(-.06,1.45,.02,.09)):M.add(ell((x,y,z),r),'#fffaf0','head',.03)
    # dress + apron
    b=lambda p:cap((0,.68,0),(0,.26,0),.235,.34)(p);M.add(inter(b,half(1,.17,-1),.02),'#7a6fd0','body',.008,.2,'dress');M.both(lambda S:cap((.215*S,.675,0),(.35*S,.53,.03),.105,.10),'#7a6fd0','arm_',.03,.2,'dress')
    M.paint(lambda q:np.sqrt(((np.mod(q/.11,1)-.5)**2).sum(-1))*.11-.018,'#ffffff',.005,['dress'],.9)
    M.add(inter(inter(shell(grow(b,.014),.012),half(2,.10,-1),.01),inter(lambda q:np.abs(q[...,0])-.19,lambda q:np.maximum(.20-q[...,1],q[...,1]-.60),.03),.02),'#ff6f9c','body',.004,.2,'apron')
    M.add(box((0,.36,.335),(.085,.06,.02),.02,rot(-.25,0,0)),'#ff94b6','body',.005,.2);M.add(union(*[ell((.035*np.cos(a),.365+.035*np.sin(a),.358),.02) for a in np.arange(5)*1.2566],k=.005),'#ffffff','body',.003,0);M.add(ell((0,.365,.366),.018),'#ffd23f','body',.002,0)
    M.add(tor((0,.60,0),.268,.02),'#ff6f9c','body',.004,.1)
    # glasses
    M.both(lambda S:tor((.125*S,1.10,.335),.088,.011,rot(1.45,.28*S,0)),'#c5892b','head',.002,0);M.add(cap((-.04,1.115,.36),(.04,1.115,.36),.010),'#c5892b','head',.002,0)
    M.add(ell((0,.34,-.27),(.06,.07,.07)),'#fffaf0','tail1',.03)
    return M,bones(((0,.34,-.24),(0,.34,-.28)),(.30,1.17,-.01))
def seal(name):
    c='#86a6cf';M=Model(name)
    M.add(ell((0,.50,0),(.31,.40,.28)),c,'body');M.add(ell((0,1.02,.02),(.385,.335,.345)),c,'head',.12)
    M.both(lambda S:ell((.075*S,.965,.335),(.10,.078,.075)),'#eef5fc','head',.045,1);M.add(ell((0,1.02,.405),(.055,.038,.033)),'#2c2f45','head',.01,0)
    M.both(lambda S:ell((.36*S,.52,.06),(.055,.20,.10),rot(-.35,0,.62*S)),'#6788b6','arm_',.05,1)
    M.both(lambda S:ell((.16*S,.07,.07),(.14,.055,.19),rot(0,.35*S,0)),'#6788b6','leg_',.05,1)
    M.add(chain([(0,.28,-.20),(0,.12,-.42)],[.17,.09]),c,'tail1',.1);M.both(lambda S:ell((.10*S,.09,-.56),(.07,.03,.15),rot(0,-.5*S,0)),'#6788b6','tail2',.05)
    M.paint(ell((0,.46,.25),(.235,.33,.16)),'#eef5fc',.03)
    for x,y,z,r in((.18,1.32,.05,.05),(-.12,1.35,.0,.06),(.03,1.33,-.15,.06),(-.25,1.22,-.15,.05),(.28,1.18,-.12,.045),(.2,.7,-.2,.06),(-.17,.6,-.25,.07),(-.02,.78,-.24,.05),(.1,.45,-.3,.06)):M.paint(ell((x,y,z),(r,r,r)),'#5f7dab',.015)
    M.add(union(ell((.075,.765,.27),(.075,.05,.035),rot(0,0,.25)),ell((-.075,.765,.27),(.075,.05,.035),rot(0,0,-.25)),k=.01),'#ff4f5e','body',.006,.2);M.add(ell((0,.765,.29),.033),'#d62f42','body',.004,.2)
    M.both(lambda S:union(cap((.14*S,.975,.38),(.34*S,1.0,.34),.0065),cap((.14*S,.95,.38),(.33*S,.93,.345),.0065)),'#ffffff','head',.002,0)
    return M,bones(((0,.28,-.2),(0,.12,-.42)),None,arm=(.28,.68,.03),leg=(.14,.12,0),head=(0,.76,0))
def mole(name):
    c='#6a5565';M=Model(name)
    M.add(ell((0,.48,0),(.29,.34,.26)),c,'body')
    M.both(lambda S:cap((.13*S,.28,0),(.15*S,.1,.01),.11),c,'leg_',.06);M.both(lambda S:ell((.16*S,.065,.06),(.12,.07,.16)),'#f4a79b','leg_',.02,0)
    M.both(lambda S:cap((.25*S,.62,0),(.42*S,.42,.07),.088,.08),c,'arm_',.06);M.both(lambda S:ell((.455*S,.37,.10),(.11,.10,.05),rot(-.3,0,.3*S)),'#f4a79b','arm_',.03,0)
    for a in(-.07,0,.07):M.both(lambda S,a=a:cap(((.46+a*.6)*S,.33,.12),((.475+a)*S,.235,.155),.026,.008),'#fff2dc','arm_',.012,0)
    M.add(ell((0,.98,0),(.35,.32,.31)),c,'head',.08);M.add(chain([(0,.94,.2),(0,.95,.34),(0,.975,.43)],[.17,.11,.065]),'#8a7284','head',.06);M.add(ell((0,1.0,.475),(.07,.058,.055)),'#ff6f83','head',.012,0)
    # helmet
    h=inter(ell((0,1.06,-.02),(.385,.33,.355)),lambda q:1.125-q[...,1],.02);M.add(h,'#21a35c','head',.008,0,'helm');M.add(inter(ell((0,1.135,.04),(.40,.032,.42)),half(2,-.2,-1),.02),'#1a8a4c','head',.01,0);M.add(cap((0,1.37,-.28),(0,1.39,.22),.035),'#37c276','head',.02,0)
    M.add(cap((0,1.25,.27),(0,1.265,.37),.07),'#3a4350','head',.008,0);M.add(ell((0,1.267,.382),(.056,.056,.02)),'#fff7c9','head',.002,0)
    # overalls
    o=grow(ell((0,.44,0),(.29,.30,.26)),.012);M.add(inter(o,lambda q:q[...,1]-.44+np.clip(-q[...,2],0,1)*.0,.01),'#2f62c4','body',.006,.3,'den');M.both(lambda S:cap((.13*S,.28,0),(.145*S,.17,.005),.125,.13),'#2f62c4','leg_',.03,.3,'den')
    M.add(inter(shell(grow(ell((0,.48,0),(.29,.34,.26)),.01),.012),lambda q:np.maximum(np.abs(q[...,0])-.14,np.maximum(np.abs(q[...,1]-.52)-.10,-q[...,2])),.01),'#2f62c4','body',.005,.3,'den')
    M.both(lambda S:inter(shell(grow(ell((0,.48,0),(.29,.34,.26)),.01),.012),lambda q:np.maximum(np.abs(q[...,0]-.125*S)-.024,.55-q[...,1]),.006),'#244e9e','body',.004,.2);M.both(lambda S:ell((.115*S,.60,.235),.022),'#ffd23f','body',.002,0)
    M.paint(ell((0,.93,.28),(.2,.1,.2)),'#a58fa0',.05,a=.7)
    return M,bones(None,None,arm=(.25,.62,0),leg=(.13,.28,0),head=(0,.74,0))
def crab(name):
    c='#f2513a';M=Model(name)
    M.add(ell((0,.48,0),(.44,.30,.31)),c,'body',fur=.2);M.paint(ell((0,.38,.2),(.34,.17,.2)),'#ffd9b8',.03)
    M.both(lambda S:cap((.15*S,.70,.10),(.17*S,.90,.13),.04,.045),c,'head',.04,.2);M.both(lambda S:ell((.17*S,.95,.13),.105),'#ff6a50','head',.02,.2)
    M.both(lambda S:chain([(.40*S,.52,.06),(.56*S,.62,.12)],[.075,.06]),c,'arm_',.04,.2);M.both(lambda S:cut(ell((.64*S,.78,.15),(.15,.18,.10)),union(ell((.66*S,.93,.15),(.045,.14,.2)),k=.01),.02),'#ff6a50','arm_',.03,.2)
    for z,x in((.12,.34),(-.02,.38),(-.15,.34)):M.both(lambda S,z=z,x=x:chain([(x*S,.36,z),((x+.17)*S,.30,z*1.5),((x+.20)*S,.03,z*1.9)],[.05,.042,.016]),'#d93f2a','leg_',.03,.2)
    M.add(inter(shell(grow(ell((0,.48,0),(.44,.30,.31)),.012),.012),lambda q:np.maximum(np.abs(q[...,0])-.2,np.maximum(q[...,1]-.50,.05-q[...,2])),.02),'#fff3dc','body',.004,.2,'ap');M.paint(lambda q:np.abs((q[...,0]/.075)%1-.5)*.075-.012,'#35b0e0',.004,['ap'])
    for x,y,z in((.2,.72,-.1),(-.15,.74,-.05),(0,.75,-.15),(.28,.66,.0),(-.3,.64,-.06)):M.paint(ell((x,y,z),.035),'#c9341f',.01)
    return M,bones(None,None,arm=(.40,.52,.05),leg=(.34,.34,0),head=(0,.68,.1))
def whale(name):
    c='#4f86d9';M=Model(name)
    M.add(ell((0,.62,.0),(.56,.50,.72)),c,'body',fur=.25);M.add(chain([(0,.60,-.45),(0,.62,-.85)],[.36,.2]),c,'tail1',.2,.25);M.add(chain([(0,.62,-.85),(0,.72,-1.15)],[.2,.1]),c,'tail2',.12,.25)
    M.both(lambda S:ell((.21*S,.80,-1.27),(.26,.05,.15),rot(-.25,.45*S,.15*S)),c,'tail2',.06,.25)
    M.both(lambda S:ell((.60*S,.36,.10),(.26,.055,.15),rot(0,.3*S,-.5*S)),'#3f70bf','arm_',.07,.25)
    M.add(ell((0,1.10,-.02),(.09,.03,.08)),'#3f70bf','head',.04,.1)
    M.paint(ell((0,.28,.18),(.52,.34,.72)),'#eef6ff',.02);M.paint(lambda q:np.maximum(np.abs((q[...,0]/.105)%1-.5)*.105-.009,ell((0,.25,.2),(.48,.29,.70))(q)),'#b9cfee',.006)
    for x,y,z,r in((.3,1.0,-.1,.05),(-.25,1.03,-.2,.07),(.1,1.1,-.3,.05),(-.38,.9,.1,.045),(.42,.85,-.25,.06)):M.paint(ell((x,y,z),r),'#8fbaf2',.012)
    b=[('root',-1,(0,0,0)),('body',0,(0,.6,0)),('head',1,(0,.9,0)),('arm_L',1,(.48,.42,.1)),('leg_L',0,(0,.1,0)),('arm_R',1,(-.48,.42,.1)),('leg_R',0,(0,.1,0)),('tail1',1,(0,.6,-.5)),('tail2',7,(0,.62,-.9))]
    return M,b
def duck(name):
    c='#ffd63d';M=Model(name)
    M.add(ell((0,.19,-.02),(.14,.13,.17)),c,'body');M.add(ell((0,.37,.05),(.125,.12,.12)),c,'head',.05);M.add(ell((0,.345,.175),(.05,.018,.05)),'#ff8f24','head',.01,0)
    M.both(lambda S:ell((.13*S,.2,-.03),(.03,.07,.1),rot(-.2,0,.2*S)),'#ffc81f','arm_',.02);M.add(ell((0,.25,-.18),(.04,.05,.05)),c,'body',.05);M.both(lambda S:ell((.06*S,.02,.04),(.035,.018,.055)),'#ff8f24','leg_',.01,0);M.both(lambda S:cap((.055*S,.1,0),(.06*S,.02,.01),.015),'#ff8f24','leg_',.01,0)
    M.add(cap((0,.47,.03),(.01,.53,.0),.02,.006),c,'head',.03)
    return M,bones(None,None,arm=(.12,.24,0),leg=(.055,.1,0),head=(0,.28,.02))
CHEEK=dict(bori='#ff9a86',huhu='#ffab9c',kong='#ff9d7a',toto='#ffa3b8',mole='#c98a95',mei='#ffb3a6',duck='#ff9d5c',dalsu=None,peli='#ffc4cf',whale='#ff9fc0',crab=None)
def face(M,meta,k):
    x,y,z,w,h=meta['eye'];M.trim=[(lambda p:np.minimum(ell((x,y,z),(w*1.12,h*1.12,w*1.2))(p),ell((-x,y,z),(w*1.12,h*1.12,w*1.2))(p)),.06,.0)]
    if meta['mouth']:
        a,b,c,d=meta['mouth'];M.trim.append((ell((a,b+.02,c),(d*.9,d*.7,d)),.09,.12))
    M.trim.append((ell((0,y-.09,z+.07),(.075,.055,.08)),.08,.1))
    c=CHEEK.get(k)
    if c:
        cx=x+w*.95;cy=y-h*1.25;cz=z-.03
        M.paint(ell((cx,cy,cz),(w*.95,w*.62,w*1.5)),c,w*.55,a=.75);M.paint(ell((-cx,cy,cz),(w*.95,w*.62,w*1.5)),c,w*.55,a=.75)
def hats():
    H={}
    def mk(n,f):M=Model(n);M.fur=.15;f(M);H[n]=M
    def rain(M):
        M.add(inter(ell((0,.02,0),(.415,.30,.375)),half(1,0,-1),.02),'#ffc21f',k=.01);M.add(inter(ell((0,-.01,-.03),(.56,.06,.56)),half(1,-.06,-1),.02),'#ffb400',k=.03);M.add(tor((0,.035,0),.40,.022,sz=.9),'#e23b32',k=.005);M.add(ell((0,.05,.375),(.05,.05,.03)),'#ffffff',k=.004)
        M.add(cap((0,.05,.38),(0,.05,.405),.032,.03),'#8fe0ff',k=.002)
    def crown(M):
        c=shell(lambda p:np.sqrt(p[...,0]**2+p[...,2]**2)-.27-.15*(p[...,1]),.02);a=lambda p:np.abs(((np.arctan2(p[...,0],p[...,2])/6.2832*7)%1)-.5)*2
        M.add(inter(c,lambda p:np.maximum(-p[...,1],p[...,1]-.10-.16*a(p)),.02),'#ffcb2e');M.add(tor((0,.02,0),.28,.03),'#f0a800',k=.01)
        for i in range(7):t=(i+.0)*6.2832/7;M.add(ell((.325*np.sin(t),.28,.325*np.cos(t)),.035),'#ff5d86',k=.004);M.add(ell((.30*np.sin(t+.45),.07,.30*np.cos(t+.45)),.03),'#37b6ff',k=.004)
    def wreath(M):
        M.add(tor((0,0,0),.34,.045,sz=.95),'#3e9a4a')
        for i in range(11):
            t=i*6.2832/11;c=V(.35*np.sin(t),.03,.335*np.cos(t));col=['#ff6f9c','#ffffff','#ffd23f','#b58cff'][i%4]
            for j in range(5):u=j*1.2566;d=V(np.cos(t)*np.cos(u),np.sin(u),-np.sin(t)*np.cos(u));q=c+d*.05;M.add(ell(q,.04),col,k=.006)
            M.add(ell(c+V(np.sin(t),.2,np.cos(t))*.035,.03),'#ffb400' if col!='#ffd23f' else '#ffffff',k=.004)
    def wizard(M):
        M.add(inter(ell((0,-.01,0),(.56,.05,.54)),half(1,-.05,-1),.01),'#4a3bb0');M.add(chain([(0,0,0),(.0,.25,0),(.05,.45,-.03),(.16,.60,-.06)],[.34,.21,.10,.025]),'#5a49cc',k=.05);M.paint(half(1,-.2),'#4a3bb0');M.add(tor((0,.06,0),.325,.03),'#ffcb2e',k=.006)
        for x,y,z in((.12,.2,.20),(-.14,.15,.24),(.02,.34,.15),(-.2,.16,-.14),(.2,.14,-.16),(0,.3,-.16),(-.26,.1,.06),(.27,.1,.05)):M.paint(ell((x,y,z),.04),'#ffe27a',.006)
    def pirate(M):
        M.add(inter(ell((0,.02,0),(.38,.26,.35)),half(1,0,-1),.02),'#2a2f45');f=lambda p:np.sqrt(p[...,0]**2+(p[...,2]*1.05)**2)-.40-.16*np.clip(p[...,1],0,1)
        M.add(inter(shell(f,.022),lambda p:np.maximum(-p[...,1]-.02,p[...,1]-.13-.12*np.cos(np.arctan2(p[...,0],p[...,2])*3)),.02),'#343a56',k=.03)
        M.add(ell((0,.15,.45),(.075,.07,.03)),'#ffffff',k=.004);M.add(box((0,.085,.45),(.04,.03,.022),.01),'#ffffff',k=.01);M.both(lambda S:ell((.028*S,.15,.478),.018),'#2a2f45','body',.002)
    def straw(M):
        M.add(inter(ell((0,0,0),(.58,.05,.55)),half(1,-.05,-1),.01),'#ffe08a');M.add(inter(ell((0,.02,0),(.33,.24,.31)),half(1,0,-1),.02),'#ffe08a',k=.03);M.paint(lambda p:np.abs(((p[...,0]**2+p[...,2]**2)**.5*22)%1-.5)*.045-.006,'#d9ad4f',.005);M.add(tor((0,.05,0),.325,.03,sz=.95),'#f4493f',k=.005)
        for j in range(5):u=j*1.2566;M.add(ell((.2+.05*np.cos(u),.09+.05*np.sin(u),.29),.038),'#ffffff',k=.004)
        M.add(ell((.2,.09,.315),.03),'#ffb400',k=.003)
    def capt(M):
        M.add(inter(ell((0,.07,0),(.42,.15,.38)),half(1,.03,-1),.02),'#ffffff');M.add(inter(ell((0,0,0),(.37,.2,.34)),lambda p:np.abs(p[...,1]-.02)-.045,.01),'#1d2f5c',k=.004);M.add(inter(ell((0,-.02,.28),(.24,.03,.17)),half(2,.12,-1),.01),'#12203f',k=.006);M.add(ell((0,.09,.345),(.055,.05,.03)),'#ffcb2e',k=.003)
    for n,f in dict(rain=rain,crown=crown,wreath=wreath,wizard=wizard,pirate=pirate,straw=straw,capt=capt).items():mk(n,f)
    return H
B=((-.72,-.02,-.62),(.72,1.62,.62))
L=dict(
 bori=(lambda:otter('bori'),((-.62,-.02,-1.1),(.62,1.5,.55)),9500,1024,dict(eye=[.172,1.135,.305,.092,.110],mouth=[0,.95,.40,.07],hat=[0,1.24,-.01,.40])),
 huhu=(lambda:owl('huhu'),((-.6,-.02,-.6),(.6,1.62,.55)),9500,1024,dict(eye=[.150,1.085,.325,.112,.126],mouth=None,hat=[0,1.24,-.02,.40])),
 kong=(lambda:turtle('kong'),((-.62,-.02,-.55),(.62,1.55,.6)),9500,1024,dict(eye=[.178,1.145,.318,.094,.116],mouth=[0,.945,.425,.11],hat=[0,1.27,0,.41])),
 peli=(lambda:pelican('peli'),((-.56,-.02,-.6),(.56,1.52,.8)),7500,768,dict(eye=[.128,1.185,.230,.062,.078],mouth=None,hat=[0,1.28,0,.27])),
 mei=(lambda:goat('mei'),((-.68,-.02,-.45),(.68,1.68,.55)),8500,768,dict(eye=[.128,1.10,.298,.062,.076],mouth=[0,.965,.385,.055],hat=[0,1.3,-.02,.36])),
 toto=(lambda:seal('toto'),((-.58,-.02,-.78),(.58,1.45,.5)),7500,768,dict(eye=[.176,1.085,.298,.096,.112],mouth=[0,.915,.385,.06],hat=[0,1.2,0,.38])),
 mole=(lambda:mole('mole'),((-.64,-.02,-.45),(.64,1.5,.6)),8000,768,dict(eye=[.137,1.03,.285,.056,.068],mouth=[0,.885,.33,.06],hat=[0,1.2,0,.38])),
 dalsu=(lambda:otter('dalsu','#8c8078','#f3ece0','#27457f','#f0c040',None,True),((-.62,-.02,-1.1),(.62,1.5,.55)),8500,768,dict(eye=[.167,1.13,.310,.064,.078],mouth=[0,.925,.40,.05],hat=[0,1.24,-.01,.40])),
 crab=(lambda:crab('crab'),((-.9,-.03,-.45),(.9,1.12,.5)),6500,512,dict(eye=[.17,.965,.195,.055,.064],mouth=[0,.53,.315,.09],hat=[0,.76,0,.30])),
 whale=(lambda:whale('whale'),((-1.0,-.02,-1.55),(1.0,1.3,.85)),6000,768,dict(eye=[.42,.70,.45,.088,.108],mouth=[0,.50,.71,.16],hat=[0,1.0,0,.4])),
 duck=(lambda:duck('duck'),((-.22,-.02,-.3),(.22,.58,.28)),1800,256,dict(eye=[.068,.40,.150,.024,.030],mouth=None,hat=[0,.45,0,.12])),
)
if __name__=='__main__':
    only=sys.argv[1:] or list(L);import pickle
    for k in [x for x in only if x!='hats']:
        f,(lo,hi),tris,tex,meta=L[k];M,b=f();face(M,meta,k);m=build(M,lo,hi,.0135 if k!='duck' else .005,tris,tex,b);m['name']=k;m['meta']=meta;pickle.dump(m,open(f'/home/claude/out/{k}.pkl','wb'))

    if not sys.argv[1:] or 'hats' in only:
        for k,M in hats().items():
            m=build(M,(-.62,-.12,-.62),(.62,.72,.62),.0115,2600,384,None);m['name']='hat_'+k;m['meta']={};pickle.dump(m,open(f'/home/claude/out/hat_{k}.pkl','wb'))
