def T_(*a):pass
def obox(p,s,mt,bev,zdir,xdir,taper=1):
    z=zdir.normalized();x=(xdir-z*xdir.dot(z)).normalized();y=z.cross(x);o=box((0,0,0),s,mt,bev=bev,taper=taper);o.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4();return o
def tube(ps,r,mt,n=12,k=6):loft([(p,r,r) for p in spline(ps,k)],'tube',mt,n=n)
def grip(s,G,g,gu,side,mt,k=.86,claw=False):
    gs=g.cross(gu)*side
    gp=lambda a,q,u:G+(g*a+gs*q+gu*u)*k
    w=wr[s];b=(el[s]-w).normalized();loft([(w+b*.03,.043,.043),(w,.047,.045),(w.lerp(G,.5),.054,.050),(G-g*.03*k,.058,.052)],'poignet',mt)
    obox(G-g*.045*k,(.10*k,.072*k,.125*k),mt,.022,gu,gs)
    for i in range(4):
        u=.045-i*.034;pts=spline([gp(-.05,-.056,u),gp(0,-.070,u-.004),gp(.052,-.048,u-.006),gp(.066,.0,u-.006),gp(.05,.042,u-.004)],4);loft([(p,.021*k,.0195*k) for p in pts],'doigt',mt,n=10)
        if claw:ball(gp(.0,-.074,u-.004),.016,'steel')
    loft([(p,.022*k,.021*k) for p in spline([gp(-.06,.045,.04),gp(-.01,.066,.052),gp(.05,.056,.05)],4)],'pouce',mt,n=10)
