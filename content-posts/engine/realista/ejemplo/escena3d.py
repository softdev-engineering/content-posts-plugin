# "Aparecer en Google": una sola toma continua. Buscan en el celular, salen otras tarjetas, la tuya
# está acostada en la mesa y a oscuras; con la marca se prende la lámpara, entra tu sitio, caen las letras SEO y la ficha de Google.
import os, sys; sys.path.insert(0, os.environ['REALISTA'])
from base import *
X0 = .022
mesa(); amb = ambiente(); lam = lampara(); cel = celular(X0)
modelo('binder_notebook', (-.19, .3, 0), 18, 1, lambda o: o.name.startswith('binder_notebook_closed'))
modelo('potted_plant_04', (.21, .25, 0), filtro=lambda o: o.type == 'MESH')
otras = [carta(f'otra{i}', f'otra{i+1}.png') for i in range(3)]; tuya = carta('tuya', 'tuya.png')
goo = moneda('google', 'google.png', padre=tuya); goo.location = (.0375, -.0022, .0285)
ok = moneda('ok', 'check.png', .0062, ROSA, tuya); ok.location = (.0468, -.0046, .0205)
seo = letras('SEO', X0)
luna = luz('luna', 'AREA', (.7, .5, .7), (0, 0, .05), 0, (.45, .6, 1), .5); rel = luz('relleno', 'AREA', (-.5, -.3, .3), (0, 0, .07), 0, (.8, .87, 1), .2)
f1 = luz('foco1', 'SPOT', (-.22+X0, -.5, .3), (X0, .03, .112), 0, (.8, .87, 1), .05, spot_size=rad(15), spot_blend=.6)
f2 = luz('foco2', 'SPOT', (-.2, -.35, .35), (X0-.006, -.09, 0), 0, (.72, .82, 1), .04, spot_size=rad(17), spot_blend=.9)
salen, la, tuya_, trip, sitio, reg, goog, com = W[1][0], W[1][2], W[1][3], W[2][1], W[2][5], W[2][8], W[2][10], W[3][0]
CAM = [(0, ((.115, -.235, .165), (X0, .06, .098), 50, 4, (X0, .062, .09))), (2.2, ((.075, -.262, .15), (X0, .06, .106), 50, 4, (X0, .062, .09))),
       (3.05, ((-.028, -.55, .32), (X0, 0, .088), 55, 4.5, (X0, .02, .08))), (la-.1, ((-.02, -.53, .315), (X0, -.004, .083), 55, 4.5, (X0, .02, .08))),
       (tuya_+.3, ((0, -.37, .215), (X0-.004, -.062, .041), 55, 3.6, (X0-.006, -.098, .004))), (5.3, ((.006, -.345, .2), (X0-.004, -.064, .038), 55, 3.6, (X0-.006, -.098, .004))),
       (trip+.15, ((.03, -.64, .23), (.008, .02, .128), 46, 5.6, (.012, -.07, .02))), (sitio+.5, ((.055, -.585, .2), (.011, .02, .13), 46, 5.6, (.012, -.035, .04))),
       (com-.5, ((.07, -.56, .19), (.011, .02, .132), 46, 5.6, (.012, -.035, .04))), (com+.35, ((.03, -.6, .2), (.011, .02, .135), 46, 1.6, (.012, -.3, .05))),
       (DUR, ((0, -.62, .205), (.011, .02, .135), 46, 1.6, (.012, -.3, .05)))]
def poner(t):
    camara(t, CAM)
    k = 31 if t >= 2.02 else 8+int(max(0, min(22, (t-.15)/1.7*22)))
    br = K(t, [(2.2, 1.15), (3, 1), (la-.1, 1), (tuya_+.25, .05), (trip, .05), (trip+.3, 1), (sitio, 1.35)])
    if t < 2.6: cel.mostrar('t%02d.png' % k, 'resultados.png', s01((t-2.12)/.2), br)
    else: cel.mostrar('resultados.png', 'sitio.png', s01((t-(trip+.45))/.35), br)
    lam.encender(0 if t < trip else .5 if t < trip+.05 else .15 if t < trip+.1 else s01((t-trip-.1)/.25)*.9+.1)
    luna.data.energy = K(t, [(2.2, 2.2), (3, .5), (la-.1, .5), (tuya_+.25, .12), (trip, .12), (trip+.5, 1.2)]); rel.data.energy = K(t, [(2.2, .25), (2.9, 0), (trip, 0), (trip+.5, .4)])
    f1.data.energy = K(t, [(2.4, 0), (2.9, 6), (la-.1, 6), (tuya_+.25, .15), (5.4, .15), (trip+.2, 0)]); f2.data.energy = K(t, [(la-.1, 0), (tuya_+.3, .6), (trip, .6), (trip+.4, 0)])
    amb.default_value = K(t, [(2.2, .22), (3, .11), (la-.1, .11), (tuya_+.25, .03), (5.3, .03), (trip, .07), (trip+.4, .34)]); exposicion(K(t, [(2.2, .85), (3, 1), (trip, 1), (trip+.5, .7)]))
    for i, o in enumerate(otras):
        z = .128-.041*i; f = V(((-.004, .005, -.003)[i]+X0, .014+z*.25, z)); p = V((X0, .048+z*.25, z)); at = V(((.1, .108, .097)[i], .15+.01*i, .118-.04*i)); m = s01((t-5.3-.07*i)/.85)
        r = rebote(t, salen-.02+.22*i, .55); o.hide_render = r <= 0; o.scale = (.55+.45*r,)*3
        o.location = (p.lerp(f, r)+V((.012*math.sin(math.pi*m), -.03*math.sin(math.pi*m), 0))).lerp(at, m)+V((0, 0, .0012*math.sin(t*1.7+i*2)))
        o.rotation_euler = (rad(-10-2*(1-r)), rad((-1.5, 1, -.8)[i]+.5*math.sin(t*1.3+i)), rad((5, -4, 3)[i]*r))
    m = s01((t-(trip+.25))/1.05); tuya.scale = (1+.2*m,)*3
    tuya.location = V((X0-.006, -.098, .0012)).lerp(V((.012, -.035, .006+.0012*math.sin(t*1.7))), m)+V((0, 0, .022*math.sin(math.pi*m)))
    tuya.rotation_euler = tuple(rad(u+(v-u)*m) for u, v in ((-89.6, -12), (0, 0), (-11, -3)))
    r = aparecer(goo, t, reg+.05); goo.rotation_euler = (rad(90), 0, rad(200*(1-min(1, r))))
    aparecer(ok, t, goog+.05, .45)
    for i in range(3): ve, h, ap = caer(t, sitio+.1+.13*i); seo.o[i].hide_render = not ve; seo.poner(i, .0885, .1625, h, ap, (-4, 2, -3)[i])
correr(poner)
