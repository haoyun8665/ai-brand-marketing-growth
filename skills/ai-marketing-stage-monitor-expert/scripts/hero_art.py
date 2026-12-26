"""Deterministic inline vector satellite network; no external assets."""
from math import cos,sin,sqrt,pi

def network_markup():
    points=[]
    for i in range(88):
        z=1-2*(i+.5)/88;r=sqrt(1-z*z);a=i*pi*(3-sqrt(5))
        x=r*cos(a);y=r*sin(a)
        u=x*cos(.27)+z*sin(.27);v=-x*sin(.27)+z*cos(.27)
        yy=y*cos(-.2)-v*sin(-.2);zz=y*sin(-.2)+v*cos(-.2)
        points.append((u,yy,zz))
    xy=lambda i:(222+164*points[i][0],215+164*points[i][1])
    visible={i for i,p in enumerate(points)if p[2]>-.12}
    edges=set()
    for i,p in enumerate(points):
        neighbors=sorted((sum((p[k]-q[k])**2 for k in range(3)),j)for j,q in enumerate(points)if i!=j)[:6]
        for d,j in neighbors:
            if i in visible and j in visible and d<.36:edges.add(tuple(sorted((i,j))))
    svg=['<svg class="tech-network" viewBox="0 0 430 430" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">']
    svg.append('<circle class="mesh-rim" cx="222" cy="215" r="164"/>')
    for i,j in sorted(edges):
        a,b=xy(i),xy(j);depth=max(0,(points[i][2]+points[j][2])/2)
        svg.append(f'<line class="mesh-edge" x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" opacity="{.11+.32*depth:.3f}"/>')
    adj={i:[]for i in visible}
    for i,j in edges:adj[i].append(j);adj[j].append(i)
    seeds=sorted(visible,key=lambda i:xy(i)[1])
    for n,seed in enumerate([seeds[3],seeds[10],seeds[-5],seeds[-11]]):
        path=[seed]
        for step in range(6):
            candidates=[j for j in adj[path[-1]]if j not in path]
            if not candidates:break
            j=max(candidates,key=lambda j:points[j][2]+(.6 if n%2 else -.6)*points[j][0]+(.5 if n<2 else -.5)*points[j][1])
            path.append(j)
        coords=' '.join(f'{xy(j)[0]:.2f},{xy(j)[1]:.2f}'for j in path)
        cls='mesh-flow'+(' mesh-flow-violet'if n%2 else'')
        svg.append(f'<polyline class="{cls}" points="{coords}"/>')
    feature=sorted(visible,key=lambda i:points[i][2],reverse=True)[::5][:7]
    for i in sorted(visible,key=lambda i:points[i][2]):
        x,y=xy(i);depth=max(0,points[i][2]);radius=.8+1.2*depth
        if i in feature:
            svg.append(f'<circle class="mesh-halo" cx="{x:.2f}" cy="{y:.2f}" r="7"/>')
            cls='mesh-node mesh-node-feature'+(' mesh-node-violet'if feature.index(i)%2 else'')
            radius=2.15
        else:cls='mesh-node'
        svg.append(f'<circle class="{cls}" cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" opacity="{.3+.64*depth:.3f}"/>')
    svg.append('</svg>')
    return '<div class="hero-tech-glow" aria-hidden="true"><span class="tech-aura"></span>'+''.join(svg)+'</div>'
