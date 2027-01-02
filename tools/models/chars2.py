# 2등신 친구들: 커다란 머리, 짧은 팔다리, 납작하고 동그란 눈
import sys;sys.path.insert(0,'/home/claude/m')
from sdf import *
import sdf;sdf.CW=.0032
from chars import hats
HN=.93
def B(f,s=.70,dy=0,dz=0):t=V(0,dy,dz);return lambda p:s*f((p-t)/s)
def H(f,s=1.25,o=1.10,dz=0):n=V(0,HN,dz);c=V(0,o,0);return lambda p:s*f((p-n)/s+c)
def bones(tail=None,ears=None,arm=(.185,.455,0),leg=(.10,.19,0),head=(0,.53,0)):
    b=[('root',-1,(0,0,0)),('body',0,(0,.22,0)),('head',1,head)]
    for s,S in(('L',1),('R',-1)):b+=[('arm_'+s,1,(arm[0]*S,arm[1],arm[2])),('leg_'+s,0,(leg[0]*S,leg[1],leg[2]))]
    if tail:b+=[('tail1',1,tail[0]),('tail2',len(b),tail[1])]
    if ears:
        for s,S in(('L',1),('R',-1)):b+=[('ear_'+s,2,(ears[0]*S,ears[1],ears[2]))]
    return b
def body(M,c,r=(.225,.235,.195),y=.335):M.add(ell((0,y,0),r),c,'body');M.add(cap((0,.36,0),(0,.52,0),.15,.13),c,'body',.1)
def limbs(M,c,foot=None,hand=None,arm=.064,leg=.083):
    M.both(lambda S:cap((.10*S,.20,0),(.11*S,.085,.0),leg),c,'leg_',.05)
    M.both(lambda S:ell((.115*S,.056,.042),(.098,.060,.132),rot(0,.16*S,0)),foot or c,'leg_',.04 if not foot else .012)
    M.both(lambda S:cap((.18*S,.465,0),(.315*S,.30,.035),arm*1.05,arm*.95),c,'arm_',.05)
    M.both(lambda S:ell((.332*S,.272,.045),(.075,.078,.07)),hand or c,'arm_',.035 if not hand else .012)
def head(M,c,r=(.475,.425,.435),cheek=(.485,.315,.405),cy=.850,id=None):
    M.fur=min(M.fur,.14)
    M.add(ell((0,HN,0),r),c,'head',.05,id=id);M.add(ell((0,cy,.015),cheek),c,'head',.16,id=id)
def surf(M,x,y):
    z=np.arange(1.1,-.2,-.004,np.float32);p=np.stack([np.full_like(z,x),np.full_like(z,y),z],-1);d=M.d(p);i=int(np.argmax(d<0));return float(z[i])
def otter(name,fur='#bb7c48',light='#fff0d8',coat='#ffd238',trim='#f5a623',scarf='#f2544b',old=False):
    M=Model(name);body(M,fur,(.19,.21,.165));limbs(M,fur);head(M,fur)
    M.both(lambda S:ell((.070*S,.790,.392),(.098,.072,.072)),light,'head',.05);M.add(ell((0,.748,.365),(.075,.05,.07)),light,'head',.05)
    M.nose=[.845,.058,.040,'#3d2320' if not old else '#4a3a3a']
    M.both(lambda S:ell((.385*S,1.205,-.04),(.092,.092,.055)),fur,'ear_',.03);M.paint(lambda q:np.minimum(ell((.392,1.205,.015),(.050,.052,.06))(q),ell((-.392,1.205,.015),(.050,.052,.06))(q)),'#ffb9a0' if not old else '#d8c6bb',.012)
    M.paint(ell((0,.735,.30),(.315,.165,.30)),light,.028)
    M.add(chain([(0,.20,-.15),(0,.115,-.32),(0,.13,-.48)],[.10,.088,.072]),fur,'tail1',.06);M.add(chain([(0,.13,-.48),(0,.20,-.62)],[.072,.045]),fur,'tail2',.05)
    M.both(lambda S:ell((.185*S,1.115,.385),(.050,.017,.04),rot(0,0,-.22*S)) if not old else ell((.19*S,1.085,.395),(.095,.040,.045),rot(0,0,-.16*S)),'#7d4a28' if not old else '#ffffff','head',.012,0)
    if old:
        M.both(lambda S:ell((.110*S,.768,.455),(.120,.056,.046),rot(0,0,-.32*S)),'#ffffff','head',.02,0);M.add(union(ell((0,.680,.350),(.17,.095,.085)),ell((0,.600,.340),(.10,.085,.065)),k=.06),'#ffffff','head',.03,0)
    bd=lambda p:smin(cap((0,.475,0),(0,.215,0),.188,.262)(p),ell((0,.45,0),(.215,.11,.19))(p),.05)
    M.add(inter(bd,half(1,.150,-1),.03),coat,'body',.008,0,'coat');M.add(tor((0,.163,0),.245,.020),trim,'body',.006,0)
    M.both(lambda S:cap((.165*S,.465,0),(.283*S,.338,.028),.084,.092),coat,'arm_',.03,0,'coat');M.both(lambda S:tor((.283*S,.338,.028),.074,.022,rot(.12,0,.75*S)),trim,'arm_',.006,0)
    for y in(.385,.285):M.add(ell((0,y,.188+(.475-y)*.285+.006),(.027,.027,.016)),'#3f7be0' if not old else '#ffd85a','body',.004,0)
    if scarf:
        M.add(tor((0,.500,0),.185,.062,sy=.95),scarf,'body',.008,0,'scarf');M.add(ell((.105,.475,.200),(.052,.046,.042)),scarf,'body',.012,0,'scarf');M.add(chain([(.115,.46,.215),(.140,.37,.245)],[.036,.050]),scarf,'body',.012,0,'scarf')
        M.paint(lambda p:np.abs(((np.arctan2(p[...,0],p[...,2])*1.6)%1)-.5)*.2-.026,'#ffffff',.006,['scarf'],.95)
    return M,bones(((0,.20,-.15),(0,.13,-.48)),(.36,1.17,-.04))
def owl(name):
    c='#8173e0';w='#6656cb';cr='#fff3de';M=Model(name)
    M.add(ell((0,.345,0),(.255,.265,.22)),c,'body',id='b');head(M,c,cheek=(.50,.32,.42))
    M.both(lambda S:ell((.175*S,.895,.215),(.235,.235,.225)),cr,'head',.02,0,'disc');M.add(ell((0,.80,.28),(.16,.11,.15)),cr,'head',.06,0,'disc')
    M.add(union(ell((0,.805,.445),(.050,.046,.045)),cap((0,.80,.46),(0,.765,.475),.032,.016),k=.03),'#ffa62b','head',.012,0)
    M.both(lambda S:chain([(.27*S,1.19,.0),(.345*S,1.30,-.01),(.385*S,1.385,-.02)],[.115,.082,.045]),w,'ear_',.07)
    M.both(lambda S:ell((.262*S,.345,.0),(.062,.175,.125),rot(.05,0,.34*S)),w,'arm_',.03,1,'wing')
    M.paint(ell((0,.30,.19),(.175,.195,.17)),'#efe8ff',.02,['b'])
    def hearts(q):
        u=((q[...,0]+.5*((np.floor(q[...,1]/.066))%2)*.10)/.10)%1-.5;v=(q[...,1]%.066)/.066-.5
        return np.maximum(np.sqrt((u*.10)**2+(v*.066)**2)-.013,ell((0,.30,.19),(.145,.165,.2))(q))
    M.paint(hearts,'#a99bee',.006,['b'])
    M.both(lambda S:ell((.11*S,.040,.055),(.088,.042,.105)),'#ffa62b','leg_',.02,0);M.both(lambda S:cap((.10*S,.14,0),(.11*S,.05,.02),.048,.045),'#ffa62b','leg_',.03,0)
    M.add(ell((0,.17,-.20),(.10,.045,.11),rot(.5,0,0)),w,'body',.05)
    R=rot(.80,0,0)
    M.both(lambda S:tor((.150*S,1.220,.275),.100,.034,R),'#ff7ba6','head',.006,0);M.both(lambda S:ell((.150*S,1.220,.275),(.094,.026,.094),R),'#a5ecff','head',.002,0);M.add(cap((-.045,1.235,.285),(.045,1.235,.285),.022),'#ff7ba6','head',.01,0)
    M.add(shell(inter(ell((0,HN,0),(.512,.427,.452)),lambda q:np.abs(q[...,1]-1.120-q[...,2]*.25)-.026,.004),.007),'#9a3f72','head',.004,0)
    M.add(box((.215,.235,.155),(.085,.066,.042),.03,rot(0,.75,0)),'#27c0a5','body',.006,0);M.add(box((.221,.262,.166),(.089,.040,.046),.025,rot(0,.75,0)),'#179783','body',.004,0);M.add(ell((.252,.238,.196),(.018,.018,.018)),'#ffdc62','body',.003,0)
    s=ell((0,.345,0),(.264,.274,.229));M.add(inter(shell(s,.007),lambda q:np.abs(q[...,0]*.80+(q[...,1]-.36)*.95)-.018,.004),'#179783','body',.004,0)
    return M,bones(None,(.29,1.20,0),arm=(.215,.47,0),leg=(.10,.14,0))
def turtle(name):
    g='#9be07c';M=Model(name);M.fur=.16
    body(M,g,(.215,.235,.185));limbs(M,g,leg=.09,arm=.07);head(M,g,(.50,.425,.445),(.515,.30,.42))
    M.both(lambda S:ell((.030*S,.868,.445),(.010,.008,.010)),'#4f9a48','head',.004,0)
    sh=ell((0,.375,-.095),(.300,.300,.225))
    def hexes(q):
        u=q[...,0]/.165;v=(q[...,1]-.375)/.165
        def hx(x,y):
            ax=np.mod(x,1)-.5;ay=np.mod(y,1.7320508)-.8660254;bx=np.mod(x-.5,1)-.5;by=np.mod(y-.8660254,1.7320508)-.8660254
            w=(ax*ax+ay*ay)<(bx*bx+by*by);gx=np.where(w,ax,bx);gy=np.where(w,ay,by);return .5-np.maximum(np.abs(gx),np.abs(gx)*.5+np.abs(gy)*.8660254)
        return (hx(u,v)-.07)*.165
    M.add(inter(lambda p:sh(p)-np.clip(hexes(p),0,.04)*.38,half(2,-.07,1),.05),'#ef7a3c','body',.012,0,'shell')
    M.add(tor((0,.375,-.07),.300,.043,rot(1.5708,0,0)),'#ffe3a0','body',.012,0)
    M.paint(hexes,'#a8481f',.008,['shell']);M.paint(lambda q:.030-hexes(q),'#ffa964',.02,['shell'],.9);M.paint(lambda q:.052-hexes(q),'#ffd092',.016,['shell'],.8)
    M.paint(ell((0,.315,.16),(.150,.185,.12)),'#fff6cf',.014);M.paint(lambda q:np.maximum(np.abs((q[...,1]%.082)-.04)-.005,ell((0,.315,.16),(.118,.155,.12))(q)),'#efdb9c',.006)
    M.paint(ell((0,.745,.33),(.23,.085,.16)),'#d9f7b4',.05,a=.9)
    for x,y,z,r in((.26,1.27,.05,.05),(-.20,1.30,.03,.042),(.05,1.34,-.1,.06),(-.36,1.18,-.1,.05),(.40,1.13,-.14,.05),(-.06,1.25,-.32,.06)):M.paint(ell((x,y,z),r),'#74c95c',.014)
    M.add(inter(shell(ell((0,HN,0),(.516,.441,.461)),.014),lambda q:np.abs(q[...,1]-1.165-q[...,2]*.10)-.036,.006),'#3d86f2','head',.004,0)
    M.add(cap((0,1.215,.375),(0,1.235,.445),.078,.072),'#56606f','head',.008,0);M.add(tor((0,1.236,.452),.064,.015,rot(1.35,0,0)),'#dfe6ee','head',.003,0);M.add(ell((0,1.236,.455),(.058,.058,.024),rot(-.2,0,0)),'#fff6b8','head',.002,0)
    M.add(tor((0,.505,.0),.178,.052),'#ff6f61','body',.008,0,'scarf');M.add(union(ell((-.085,.450,.205),(.062,.048,.028),rot(0,0,.9)),ell((-.02,.478,.215),(.034,.034,.034)),k=.02),'#ff6f61','body',.01,0,'scarf')
    M.paint(lambda q:np.sqrt(((np.mod(q/.066,1)-.5)**2).sum(-1))*.066-.012,'#ffffff',.004,['scarf'],.95)
    M.add(cap((0,.15,-.20),(0,.10,-.34),.055,.020),g,'tail1',.04)
    return M,bones(((0,.15,-.20),(0,.11,-.30)),None)
def pelican(name):
    w='#ffffff';M=Model(name);M.fur=.2
    M.add(ell((0,.345,-.01),(.245,.255,.225)),w,'body');head(M,w,(.455,.39,.41),(.44,.27,.38),.86)
    M.add(chain([(0,.840,.34),(0,.822,.50),(0,.815,.625)],[.095,.078,.052]),'#ffc04a','head',.02,0,'beak');M.add(chain([(0,.765,.30),(0,.735,.44),(0,.765,.575)],[.085,.095,.040]),'#ff9a4d','head',.02,0,'pouch')
    M.both(lambda S:ell((.255*S,.35,-.01),(.058,.170,.122),rot(.08,0,.32*S)),'#dfeaf7','arm_',.03,1);M.both(lambda S:ell((.300*S,.235,-.03),(.045,.085,.08),rot(.15,0,.38*S)),'#6f83a6','arm_',.03,1)
    M.both(lambda S:ell((.105*S,.040,.055),(.086,.040,.110)),'#ffa23a','leg_',.02,0);M.both(lambda S:cap((.10*S,.15,0),(.105*S,.05,.02),.042,.040),'#ffa23a','leg_',.03,0)
    M.add(chain([(0,.30,-.19),(0,.26,-.33)],[.075,.04]),w,'tail1',.05)
    M.add(inter(ell((0,1.205,-.03),(.375,.185,.345)),half(1,1.155,-1),.02),'#3a7be0','head',.008,0,'cap');M.add(tor((0,1.165,-.03),.345,.036,sz=.95),'#2458b0','head',.005,0)
    M.add(inter(ell((0,1.150,.30),(.24,.030,.17),rot(.10,0,0)),half(2,.20,-1),.01),'#2458b0','head',.006,0);M.add(ell((0,1.245,.285),(.050,.050,.026)),'#ffdc62','head',.003,0)
    M.add(box((-.225,.225,.10),(.095,.074,.042),.03,rot(0,-.75,0)),'#b97844','body',.006,0);M.add(box((-.231,.257,.108),(.099,.045,.047),.025,rot(0,-.75,0)),'#96592c','body',.004,0);M.add(ell((-.262,.222,.145),(.018,.018,.018)),'#ffdc62','body',.003,0)
    s=ell((0,.345,-.01),(.254,.264,.234));M.add(inter(shell(s,.007),lambda q:np.abs(-q[...,0]*.80+(q[...,1]-.36)*.95)-.018,.004),'#96592c','body',.004,0)
    return M,bones(((0,.30,-.18),(0,.27,-.27)),None,arm=(.21,.47,0),leg=(.10,.15,0))
def goat(name):
    c='#fff1dc';M=Model(name);body(M,c,(.18,.20,.155));limbs(M,c,'#8a6f5c',hand='#8a6f5c');head(M,c,(.455,.42,.42),(.45,.30,.395))
    M.add(ell((0,.790,.345),(.150,.095,.115)),'#fffaf0','head',.07);M.add(union(ell((0,.832,.455),(.042,.024,.022)),ell((0,.818,.458),(.022,.024,.02)),k=.01),'#f09a92','head',.012,0)
    M.both(lambda S:ell((.515*S,.905,-.02),(.165,.080,.048),rot(0,0,-.50*S)),c,'ear_',.03);M.paint(lambda q:np.minimum(ell((.53,.895,.03),(.115,.042,.05),rot(0,0,-.5))(q),ell((-.53,.895,.03),(.115,.042,.05),rot(0,0,.5))(q)),'#ffc2b8',.014)
    M.both(lambda S:chain([(.20*S,1.27,-.03),(.275*S,1.385,-.06),(.375*S,1.385,-.10),(.405*S,1.30,-.12)],[.070,.060,.050,.036]),'#d3a56c','head',.02,0,'horn');M.paint(lambda q:np.abs(((q[...,0]**2+q[...,1]**2)**.5*15)%1-.5)*.06-.007,'#b3844f',.004,['horn'],.7)
    M.add(chain([(0,.705,.335),(0,.640,.325)],[.070,.030]),'#ffffff','head',.04)
    for x,y,z,r in((0,1.290,.235,.110),(.130,1.275,.20,.100),(-.130,1.275,.20,.100),(.075,1.355,.09,.110),(-.085,1.355,.09,.110),(0,1.33,-.05,.12)):M.add(ell((x,y,z),r),'#ffffff','head',.03)
    b=lambda p:cap((0,.475,0),(0,.195,0),.182,.262)(p);M.add(inter(b,half(1,.125,-1),.02),'#9086ea','body',.008,0,'dress');M.both(lambda S:cap((.160*S,.465,0),(.262*S,.365,.022),.086,.082),'#9086ea','arm_',.03,0,'dress')
    M.paint(lambda q:np.sqrt(((np.mod(q/.088,1)-.5)**2).sum(-1))*.088-.016,'#ffffff',.005,['dress'])
    M.add(inter(inter(shell(grow(b,.011),.010),half(2,.07,-1),.01),inter(lambda q:np.abs(q[...,0])-.140,lambda q:np.maximum(.150-q[...,1],q[...,1]-.40),.03),.02),'#ff86ac','body',.004,0,'apron')
    M.add(union(*[ell((.032*np.cos(a),.275+.032*np.sin(a),.257),.020) for a in np.arange(5)*1.2566],k=.005),'#ffffff','body',.003,0);M.add(ell((0,.275,.266),.017),'#ffd23f','body',.002,0);M.add(tor((0,.405,0),.206,.017),'#ff86ac','body',.004,0)
    M.glass=True
    M.add(ell((0,.24,-.235),(.055,.060,.06)),'#ffffff','tail1',.03)
    return M,bones(((0,.24,-.19),(0,.24,-.25)),(.42,.965,-.01))
def seal(name):
    c='#8dbdf2';d='#6a9fe0';w='#f6fbff';M=Model(name)
    M.add(ell((0,.335,0),(.255,.275,.225)),c,'body');head(M,c)
    for a,h in((-.5,.085),(0,.13),(.5,.085)):M.add(cap((a*.05,1.34,.06),(a*.17,1.34+h,.09),.034,.018),d,'head',.02,0)
    M.both(lambda S:ell((.235*S,1.085,.395),(.052,.030,.04),rot(0,0,-.25*S)),w,'head',.012,0)
    M.both(lambda S:ell((.068*S,.795,.400),(.098,.072,.068)),w,'head',.045);M.nose=[.845,.050,.036,'#2f3350']
    M.both(lambda S:ell((.270*S,.330,.04),(.050,.150,.085),rot(-.25,0,.60*S)),d,'arm_',.04);M.both(lambda S:ell((.125*S,.048,.060),(.115,.046,.150),rot(0,.35*S,0)),d,'leg_',.04)
    M.add(chain([(0,.20,-.14),(0,.10,-.32)],[.13,.075]),c,'tail1',.1);M.both(lambda S:ell((.080*S,.075,-.425),(.060,.028,.115),rot(0,-.5*S,0)),d,'tail2',.05)
    M.paint(ell((0,.30,.17),(.175,.225,.14)),w,.022)
    for x,y,z,r in((.22,1.27,.06,.05),(-.15,1.32,.0,.058),(.05,1.33,-.14,.06),(-.33,1.17,-.14,.05),(.37,1.12,-.12,.045)):M.paint(ell((x,y,z),r),d,.015)
    M.add(union(ell((.064,.478,.222),(.064,.046,.032),rot(0,0,.25)),ell((-.064,.478,.222),(.064,.046,.032),rot(0,0,-.25)),k=.01),'#ff5e6c','body',.006,0);M.add(ell((0,.478,.238),.028),'#dd3a50','body',.004,0);M.add(tor((0,.495,0),.190,.020),'#ff5e6c','body',.004,0)
    return M,bones(((0,.20,-.14),(0,.10,-.32)),None,arm=(.215,.46,.02),leg=(.10,.10,0))
def mole(name):
    c='#8f7180';pk='#ffb3a8';M=Model(name);body(M,c,(.225,.235,.20));head(M,c,(.48,.40,.43),(.485,.30,.41))
    M.both(lambda S:cap((.10*S,.20,0),(.11*S,.085,0),.084),c,'leg_',.05);M.both(lambda S:ell((.115*S,.052,.045),(.098,.056,.126),rot(0,.16*S,0)),pk,'leg_',.02,0)
    M.both(lambda S:cap((.18*S,.465,0),(.315*S,.31,.035),.068,.062),c,'arm_',.05);M.both(lambda S:ell((.345*S,.268,.060),(.088,.082,.055),rot(-.2,0,.3*S)),pk,'arm_',.02,0)
    for a in(-.045,0,.045):M.both(lambda S,a=a:cap(((.35+a*.8)*S,.225,.085),((.355+a)*S,.185,.100),.020,.012),'#fff4e2','arm_',.01,0)
    M.add(ell((0,.800,.355),(.140,.090,.125)),'#c5a5b3','head',.07);M.add(ell((0,.838,.480),(.068,.056,.052)),'#ff7f92','head',.012,0)
    h=inter(ell((0,HN+.02,-.03),(.530,.440,.470)),lambda q:1.100-q[...,1]+q[...,2]*.10,.02);M.add(h,'#35c07a','head',.008,0,'helm');M.add(inter(shell(ell((0,HN+.02,-.03),(.545,.452,.484)),.018),lambda q:np.abs(q[...,1]-1.110-q[...,2]*.10)-.022,.01),'#1f9c5d','head',.006,0)
    M.add(cap((0,1.345,-.26),(0,1.385,.10),.038),'#5fdb9c','head',.03,0);M.add(cap((0,1.235,.345),(0,1.255,.430),.085,.080),'#4b5563','head',.008,0);M.add(ell((0,1.257,.438),(.066,.066,.026)),'#fff6b8','head',.002,0)
    o=grow(ell((0,.335,0),(.225,.235,.20)),.012);M.add(inter(o,lambda q:q[...,1]-.33,.01),'#4a83e8','body',.006,0,'den');M.both(lambda S:cap((.10*S,.20,0),(.108*S,.125,.0),.096,.099),'#4a83e8','leg_',.03,0,'den')
    bb=grow(ell((0,.335,0),(.225,.235,.20)),.012);M.add(inter(shell(bb,.012),lambda q:np.maximum(np.abs(q[...,0])-.105,np.maximum(np.abs(q[...,1]-.36)-.065,-q[...,2])),.01),'#4a83e8','body',.005,0,'den')
    M.both(lambda S:inter(shell(bb,.012),lambda q:np.maximum(np.abs(q[...,0]-.095*S)-.020,.38-q[...,1]),.006),'#3769c8','body',.004,0);M.both(lambda S:ell((.088*S,.412,.190),.019),'#ffdc62','body',.002,0);M.add(ell((0,.345,.212),(.045,.036,.014)),'#6fa0f5','body',.003,0)
    return M,bones(None,None)
def crab(name):
    c='#ff6f55';M=Model(name);M.fur=.16
    M.add(ell((0,.50,0),(.50,.38,.36)),c,'body');M.paint(ell((0,.34,.25),(.36,.17,.2)),'#ffe3c4',.03)
    M.both(lambda S:cap((.17*S,.80,.12),(.185*S,.98,.15),.045,.05),c,'head',.04);M.both(lambda S:ell((.19*S,1.045,.15),.135),'#ff8a70','head',.02)
    M.both(lambda S:chain([(.44*S,.52,.06),(.57*S,.60,.12)],[.082,.068]),c,'arm_',.04);M.both(lambda S:cut(ell((.66*S,.76,.15),(.175,.195,.12)),union(ell((.68*S,.94,.15),(.045,.13,.2)),k=.01),.03),'#ff8a70','arm_',.03)
    for z,x in((.12,.34),(-.02,.38),(-.15,.34)):M.both(lambda S,z=z,x=x:chain([(x*S,.30,z),((x+.13)*S,.20,z*1.5),((x+.15)*S,.045,z*1.9)],[.062,.055,.038]),'#f05a42','leg_',.03)
    M.add(inter(shell(grow(ell((0,.50,0),(.50,.38,.36)),.012),.012),lambda q:np.maximum(np.abs(q[...,0])-.19,np.maximum(q[...,1]-.42,.05-q[...,2])),.02),'#fff8e8','body',.004,0,'ap');M.paint(lambda q:np.abs((q[...,0]/.075)%1-.5)*.075-.012,'#58c4f0',.004,['ap'])
    for x,y,z in((.24,.78,-.1),(-.18,.82,-.05),(0,.84,-.15),(.33,.68,.0),(-.35,.68,-.06)):M.paint(ell((x,y,z),.038),'#e04a34',.01)
    return M,bones(None,None,arm=(.43,.52,.05),leg=(.34,.30,0),head=(0,.78,.1))
def whale(name):
    c='#6fabf0';M=Model(name);M.fur=.16
    M.add(ell((0,.66,.0),(.66,.58,.72)),c,'body');M.add(chain([(0,.62,-.45),(0,.66,-.80)],[.36,.19]),c,'tail1',.22);M.add(chain([(0,.66,-.80),(0,.80,-1.02)],[.19,.10]),c,'tail2',.12)
    M.both(lambda S:ell((.20*S,.90,-1.12),(.235,.060,.145),rot(-.25,.45*S,.18*S)),c,'tail2',.06);M.both(lambda S:ell((.70*S,.38,.12),(.24,.065,.15),rot(0,.3*S,-.5*S)),'#5590da','arm_',.07)
    M.add(ell((0,1.22,-.02),(.10,.035,.09)),'#5590da','head',.04)
    M.paint(ell((0,.27,.18),(.64,.36,.74)),'#f5faff',.02);M.paint(lambda q:np.maximum(np.abs((q[...,0]/.13)%1-.5)*.13-.009,ell((0,.22,.2),(.56,.28,.70))(q)),'#cfe2fa',.006)
    for x,y,z,r in((.34,1.1,-.1,.06),(-.28,1.14,-.2,.075),(.1,1.2,-.3,.06)):M.paint(ell((x,y,z),r),'#a5d0fb',.012)
    return M,[('root',-1,(0,0,0)),('body',0,(0,.6,0)),('head',1,(0,.9,0)),('arm_L',1,(.55,.45,.1)),('leg_L',0,(0,.1,0)),('arm_R',1,(-.55,.45,.1)),('leg_R',0,(0,.1,0)),('tail1',1,(0,.62,-.5)),('tail2',7,(0,.66,-.85))]
def duck(name):
    c='#ffe04f';M=Model(name);M.fur=.2
    M.add(ell((0,.135,-.01),(.125,.110,.135)),c,'body');M.add(ell((0,.335,.03),(.170,.150,.155)),c,'head',.04);M.add(ell((0,.305,.190),(.052,.022,.042)),'#ff9c35','head',.01,0)
    M.both(lambda S:ell((.118*S,.145,-.01),(.028,.055,.07),rot(-.2,0,.3*S)),'#ffd02e','arm_',.02);M.add(ell((0,.175,-.135),(.035,.04,.045)),c,'body',.05);M.both(lambda S:ell((.055*S,.018,.035),(.038,.018,.050)),'#ff9c35','leg_',.01,0);M.both(lambda S:cap((.05*S,.06,0),(.055*S,.02,.01),.016),'#ff9c35','leg_',.01,0)
    M.add(cap((0,.475,.02),(.012,.53,-.005),.022,.010),c,'head',.03)
    return M,bones(None,None,arm=(.11,.18,0),leg=(.05,.07,0),head=(0,.225,.02))
CHEEK=dict(bori='#ff9c86',huhu='#ffb0a2',kong='#ffae8a',toto='#ffb0c4',mole='#ffa0a6',mei='#ffb9ae',duck='#ffab66',dalsu='#f2b3a4',peli='#ffc9d2',whale='#ffa9c8',crab='#ffb08f')
def face(M,meta,k):
    if getattr(M,'nose',0):ny,nw,nh,nc=M.nose;meta['nose']=[0,ny,surf(M,0,ny)+.006,nw,nh,nc]
    x,y,w,h=meta['eye'];z=surf(M,x,y);p0=np.array([[x,y,z]],np.float32);g=np.array([float(M.d(p0+V(*(.02 if j==i else 0 for j in range(3))))[0]-M.d(p0-V(*(.02 if j==i else 0 for j in range(3))))[0]) for i in range(3)]);g/=np.linalg.norm(g);meta['eye']=[x,y,z,w,h];meta['en']=[round(float(v),3) for v in g]
    M.trim=[(lambda p:np.minimum(ell((x,y,z),(w*1.15,h*1.12,w*1.2))(p),ell((-x,y,z),(w*1.15,h*1.12,w*1.2))(p)),.05,.0)]
    if meta['mouth']:a,b,d=meta['mouth'];zz=surf(M,a,b);meta['mouth']=[a,b,zz+(.016 if k=='crab' else .001),d];M.trim.append((ell((a,b,zz),(d*1.1,d*.9,d)),.05,.0))
    cx=x+w*(1.25 if k!='whale' else 1.1);cy=y-h*1.05;cz=surf(M,cx,cy);r=meta.pop('ch',.062)
    M.paint(lambda p:np.minimum(ell((cx,cy,cz),(r*1.15,r*.80,r*1.6))(p),ell((-cx,cy,cz),(r*1.15,r*.80,r*1.6))(p)),CHEEK[k],r*.42,a=.85)
    if getattr(M,'glass',0):
        g=z+.018;M.both(lambda S:tor((x*S,y,g),.125,.0115,rot(1.5708-.10,.34*S,0)),'#e0a53c','head',.002,0);M.add(chain([(-x+.115,y+.02,g+.030),(0,y+.035,g+.045),(x-.115,y+.02,g+.030)],[.0105]*3),'#e0a53c','head',.002,0)
b0=((-.66,-.02,-.62),(.66,1.52,.66))
L=dict(
 bori=(lambda:otter('bori'),((-.60,-.02,-.72),(.60,1.40,.60)),9000,1024,dict(eye=[.205,.935,.074,.106],mouth=[0,.752,.060],hat=[0,1.165,-.03,.475])),
 huhu=(lambda:owl('huhu'),((-.62,-.02,-.56),(.62,1.50,.60)),9500,1024,dict(eye=[.178,.910,.080,.108],mouth=None,hat=[0,1.125,-.02,.50])),
 kong=(lambda:turtle('kong'),((-.62,-.02,-.56),(.62,1.42,.60)),9500,1024,dict(eye=[.210,.935,.074,.108],mouth=[0,.775,.085],hat=[0,1.150,0,.51])),
 peli=(lambda:pelican('peli'),((-.56,-.02,-.56),(.56,1.48,.76)),7500,768,dict(eye=[.200,.960,.062,.088],mouth=None,hat=[0,1.15,0,.46])),
 mei=(lambda:goat('mei'),((-.78,-.02,-.56),(.78,1.56,.60)),8500,768,dict(eye=[.190,.930,.056,.080],mouth=[0,.745,.052],hat=[0,1.16,-.02,.47])),
 toto=(lambda:seal('toto'),((-.62,-.02,-.62),(.62,1.42,.60)),7500,768,dict(eye=[.205,.935,.075,.107],mouth=[0,.750,.060],hat=[0,1.125,0,.50])),
 mole=(lambda:mole('mole'),((-.62,-.02,-.56),(.62,1.50,.62)),8000,768,dict(eye=[.200,.940,.058,.082],mouth=[0,.740,.056],hat=[0,1.13,0,.50])),
 dalsu=(lambda:otter('dalsu','#b5aaa0','#fbf5ea','#4d76c4','#ffd262',None,True),((-.60,-.02,-.72),(.60,1.40,.60)),8500,768,dict(eye=[.200,.945,.058,.080],mouth=None,hat=[0,1.150,-.03,.485])),
 crab=(lambda:crab('crab'),((-.92,-.03,-.50),(.92,1.24,.56)),6500,512,dict(eye=[.19,1.055,.080,.096],mouth=[0,.56,.085],hat=[0,.86,0,.34],ch=.055)),
 whale=(lambda:whale('whale'),((-1.05,-.02,-1.40),(1.05,1.45,.85)),6000,768,dict(eye=[.360,.745,.088,.120],mouth=[0,.56,.13],hat=[0,1.18,0,.44],ch=.085)),
 duck=(lambda:duck('duck'),((-.22,-.02,-.26),(.22,.58,.28)),1800,256,dict(eye=[.080,.358,.030,.042],mouth=None,hat=[0,.44,0,.16],ch=.022)),
)
if __name__=='__main__':
    import pickle;from chars import hats
    for k in(sys.argv[1:] or list(L)):
        f,(lo,hi),tris,tex,meta=L[k];M,b=f();face(M,meta,k);m=build(M,lo,hi,.0125 if k!='duck' else .005,tris,tex,b,ao=.75);m['name']=k;m['meta']=meta;pickle.dump(m,open(f'/home/claude/out/{k}.pkl','wb'))
