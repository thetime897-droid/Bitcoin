"""Weiße Bühne: die feste, helle Umgebung für alle Videos (Nutzer, 30.12.2026). Boden mit feinen Fliesen, der weich ins Weiß läuft, weiches Licht, auf Wunsch ein weißes Pult.
    buehne(mass=…)            alles steht auf dem Boden; mass = Größe der Szene (1 = Mensch, .25 = Tischgröße)
    buehne(kachel=0)          Boden ohne Linien: ruhigster Grund für Balken und Charts
    buehne(pult=y)            weißes Moderationspult, Platte bei z = 0, Hinterkante bei y; der Raum liegt dahinter
Das Bild spiegelt ein Fotostudio, die Kamera sieht immer nur Weiß. Keine Straßen, Zimmer, Himmel."""
import math
import bpy
import real as r
PULT = [None]  # Hinterkante des Pults im aktuellen Bild
WEISS = (1.02, 1.03, 1.045)


def boden(z, mass, kachel):
    m = bpy.data.materials.new("weissboden"); k = r.K(m); b = k.b; b.inputs["Roughness"].default_value = .32; b.inputs["Specular IOR Level"].default_value = .35
    g = k.n("NewGeometry"); s = k.n("SeparateXYZ"); k.v(g.outputs["Position"], s.inputs[0]); L = []

    def m2(op, a, c=None, klemm=False):
        q = k.n("Math"); q.operation = op; q.use_clamp = klemm
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: k.v(v, q.inputs[i])
        return q.outputs[0]
    for a in (0, 1) if kachel else (): f = m2("FRACT", m2("ADD", m2("DIVIDE", s.outputs[a], kachel), 500.5)); L.append(m2("SUBTRACT", 1, m2("DIVIDE", m2("ABSOLUTE", m2("SUBTRACT", f, .5)), .007), True))
    if not kachel: b.inputs["Base Color"].default_value = (.90, .905, .915, 1)
    else: fuge = m2("MULTIPLY", m2("MAXIMUM", *L), .85); k.v(k.mix(fuge, (.90, .905, .915), (.52, .56, .63), "MIX"), b.inputs["Base Color"])
    c = k.n("CameraData"); w = k.n("MapRange"); w.interpolation_type = "SMOOTHSTEP"; w.inputs["From Min"].default_value = 2.6 * mass; w.inputs["From Max"].default_value = 11 * mass; k.v(c.outputs["View Distance"], w.inputs[0])
    e = k.n("Emission"); e.inputs[0].default_value = (*WEISS, 1); x = k.n("MixShader"); k.v(w.outputs[0], x.inputs[0]); k.v(b.outputs[0], x.inputs[1]); k.v(e.outputs[0], x.inputs[2]); k.v(x.outputs[0], k.o.inputs[0])
    t = 60 * mass; o = r.flaeche([(-t, -t, z), (t, -t, z), (t, t, z), (-t, t, z)], m); o["ebene"] = "boden"; return o


def buehne(mass=1., pult=None, vorne=-1.2, breit=1.6, z=0., kachel=None, sonne=2.0, hell=.62, richtung=-38, hoehe=52):
    PULT[0] = pult
    if pult is None: boden(z, mass, .55 * mass if kachel is None else kachel)
    else: boden(-.95, 1., .55); r.kasten(-breit, breit, vorne, pult, -.035, 0, r.stoff("pultweiss", "#F1F3F6", .30, relief=0, fleck=0, lack=.25), .006); r.kasten(-breit, breit, pult - .006, pult + .008, -.036, .0045, r.stoff("pultkante", "#232833", .35, .3, relief=0, fleck=0, lack=.4), .0015)
    w = bpy.context.scene.world; t = w.node_tree; bg = next(n for n in t.nodes if n.type == "BACKGROUND"); aus = next(n for n in t.nodes if n.type == "OUTPUT_WORLD"); r.himmel(hdri="brown_photostudio_02", kraft=1.0, dreh=150); q = bg.inputs[0].links[0].from_socket
    h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = .25; h.inputs["Value"].default_value = 1; t.links.new(q, h.inputs["Color"]); mi = t.nodes.new("ShaderNodeMix"); mi.data_type = "RGBA"; mi.inputs["Factor"].default_value = .55; t.links.new(h.outputs[0], mi.inputs[6]); mi.inputs[7].default_value = (1, 1, 1.03, 1); t.links.new(mi.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = hell
    k = t.nodes.new("ShaderNodeBackground"); k.inputs[0].default_value = (*WEISS, 1); l = t.nodes.new("ShaderNodeLightPath"); x = t.nodes.new("ShaderNodeMixShader"); g = t.nodes.new("ShaderNodeBackground"); v = t.nodes.new("ShaderNodeMix"); v.data_type = "RGBA"; v.inputs["Factor"].default_value = .28; t.links.new(h.outputs[0], v.inputs[6]); v.inputs[7].default_value = (1, 1, 1, 1); t.links.new(v.outputs[2], g.inputs[0]); g.inputs[1].default_value = .95; y = t.nodes.new("ShaderNodeMixShader"); t.links.new(l.outputs["Is Glossy Ray"], y.inputs[0]); t.links.new(bg.outputs[0], y.inputs[1]); t.links.new(g.outputs[0], y.inputs[2])  # Metall spiegelt das Studio mit hellen und dunklen Flächen, sonst wirkt Gold stumpf
    t.links.new(l.outputs["Is Camera Ray"], x.inputs[0]); t.links.new(y.outputs[0], x.inputs[1]); t.links.new(k.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], aus.inputs[0])
    r.sonne(hoehe, richtung, sonne, 11, "#FFF7EE")


def werte(ev=0.):
    s = bpy.context.scene; s.view_settings.look = "None"; s.view_settings.view_transform = "Khronos PBR Neutral"; s.view_settings.exposure = ev
