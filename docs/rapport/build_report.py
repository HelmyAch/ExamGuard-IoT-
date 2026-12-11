import html
OUT = r"C:\Users\Taha Mabrook\Desktop\ExamGuard-IoT-\docs\rapport\rapport.html"
A = "#1f4e78"
m50 = [0.573,0.618,0.648,0.716,0.747,0.808,0.829,0.84,0.854,0.849,0.88,0.863,0.873,0.883,0.888,0.901,0.902,0.914,0.921,0.906,0.902,0.913,0.916,0.919,0.922,0.922,0.927,0.928,0.932,0.926]
m5095 = [0.337,0.345,0.375,0.428,0.463,0.494,0.518,0.536,0.538,0.528,0.554,0.549,0.561,0.576,0.575,0.584,0.597,0.598,0.611,0.592,0.597,0.601,0.603,0.613,0.614,0.615,0.619,0.617,0.62,0.617]

def line_chart():
    W, H = 640, 330
    L, R, T, B = 52, 20, 20, 52
    pw, ph = W - L - R, H - T - B
    lo, hi = 0.3, 1.0
    x = lambda e: L + (e - 1) / 29 * pw
    y = lambda v: T + (hi - v) / (hi - lo) * ph
    s = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif" font-size="11">']
    for i in range(0, 8):
        v = 0.3 + i * 0.1
        s.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#dde3ea"/>')
        s.append(f'<text x="{L-8}" y="{y(v)+4:.1f}" text-anchor="end" fill="#555">{v:.1f}</text>'.replace('.', ',', 1) if False else f'<text x="{L-8}" y="{y(v)+4:.1f}" text-anchor="end" fill="#555">{str(round(v,1)).replace(".", ",")}</text>')
    for e in [1, 5, 10, 15, 20, 25, 30]:
        s.append(f'<line x1="{x(e):.1f}" x2="{x(e):.1f}" y1="{T+ph}" y2="{T+ph+4}" stroke="#555"/>')
        s.append(f'<text x="{x(e):.1f}" y="{T+ph+17}" text-anchor="middle" fill="#555">{e}</text>')
    s.append(f'<line x1="{L}" x2="{L}" y1="{T}" y2="{T+ph}" stroke="#555"/><line x1="{L}" x2="{W-R}" y1="{T+ph}" y2="{T+ph}" stroke="#555"/>')
    s.append(f'<text x="{L+pw/2}" y="{H-14}" text-anchor="middle" fill="#333">Époque</text>')
    s.append(f'<text transform="translate(14 {T+ph/2}) rotate(-90)" text-anchor="middle" fill="#333">Métrique (validation)</text>')
    for data, col, dash in ((m50, A, ''), (m5095, '#c0504d', '')):
        pts = " ".join(f"{x(i+1):.1f},{y(v):.1f}" for i, v in enumerate(data))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linejoin="round"/>')
        for i, v in enumerate(data):
            s.append(f'<circle cx="{x(i+1):.1f}" cy="{y(v):.1f}" r="2.2" fill="{col}"/>')
    # annotations
    s.append(f'<text x="{x(30)-4:.1f}" y="{y(0.932)-9:.1f}" text-anchor="end" fill="{A}" font-weight="600">mAP50 final : 0,932</text>')
    s.append(f'<text x="{x(30)-4:.1f}" y="{y(0.619)-9:.1f}" text-anchor="end" fill="#c0504d" font-weight="600">mAP50-95 final : 0,619</text>')
    # legend
    s.append(f'<line x1="{L+260}" x2="{L+284}" y1="{T+ph-34}" y2="{T+ph-34}" stroke="{A}" stroke-width="2.2"/><text x="{L+290}" y="{T+ph-30}" fill="#333">mAP50</text>')
    s.append(f'<line x1="{L+350}" x2="{L+374}" y1="{T+ph-34}" y2="{T+ph-34}" stroke="#c0504d" stroke-width="2.2"/><text x="{L+380}" y="{T+ph-30}" fill="#333">mAP50-95</text>')
    s.append('</svg>')
    return "".join(s)

def bar_chart():
    data = [("person", 0.978, 0), ("tv", 0.960, 0), ("book", 0.947, 1), ("cell phone", 0.939, 1),
            ("laptop", 0.927, 1), ("headphones", 0.841, 1)]
    W, H = 640, 270
    L, R, T = 100, 50, 14
    bh, gap = 28, 14
    pw = W - L - R
    s = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif" font-size="12">']
    for i in range(0, 6):
        v = i * 0.2
        xx = L + v / 1.0 * pw
        s.append(f'<line x1="{xx:.1f}" x2="{xx:.1f}" y1="{T}" y2="{T+6*(bh+gap)}" stroke="#dde3ea"/>')
        s.append(f'<text x="{xx:.1f}" y="{T+6*(bh+gap)+16}" text-anchor="middle" fill="#555" font-size="11">{str(round(v,1)).replace(".", ",")}</text>')
    for i, (n, v, alert) in enumerate(data):
        yy = T + i * (bh + gap)
        col = A if alert else "#aab7c4"
        s.append(f'<text x="{L-10}" y="{yy+bh/2+4}" text-anchor="end" fill="#222">{n}</text>')
        s.append(f'<rect x="{L}" y="{yy}" width="{v*pw:.1f}" height="{bh}" fill="{col}" rx="2"/>')
        s.append(f'<text x="{L+v*pw+6:.1f}" y="{yy+bh/2+4}" fill="#222" font-weight="600">{str(v).replace(".", ",")}</text>')
    ly = T + 6 * (bh + gap) + 36
    s.append(f'<rect x="{L}" y="{ly-10}" width="12" height="12" fill="{A}"/><text x="{L+18}" y="{ly}" fill="#333" font-size="11">Classes déclenchant une alerte</text>')
    s.append(f'<rect x="{L+210}" y="{ly-10}" width="12" height="12" fill="#aab7c4"/><text x="{L+228}" y="{ly}" fill="#333" font-size="11">Classes sans alerte (person, tv)</text>')
    s.append('</svg>')
    return "".join(s)

def arch():
    s = ['<svg viewBox="0 0 700 470" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">',
         '<defs><marker id="ar" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="#44546a"/></marker></defs>']
    def box(x, y, w, h, t1, t2="", hl=False, fill="#f4f7fa", stroke=None):
        st = stroke or (A if hl else "#8497b0")
        f = "#dce9f5" if hl else fill
        sw = 2.4 if hl else 1.3
        out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{st}" stroke-width="{sw}"/>'
        if t2:
            out += f'<text x="{x+w/2}" y="{y+h/2-3}" text-anchor="middle" font-size="13" font-weight="700" fill="#1b2a3a">{t1}</text>'
            out += f'<text x="{x+w/2}" y="{y+h/2+14}" text-anchor="middle" font-size="10.5" fill="#44546a">{t2}</text>'
        else:
            out += f'<text x="{x+w/2}" y="{y+h/2+4}" text-anchor="middle" font-size="13" font-weight="700" fill="#1b2a3a">{t1}</text>'
        return out
    def arrow(x1, y1, x2, y2, label="", lx=None, ly=None, dash=False):
        d = ' stroke-dasharray="5 4"' if dash else ''
        out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#44546a" stroke-width="1.6"{d} marker-end="url(#ar)"/>'
        if label:
            out += f'<text x="{lx}" y="{ly}" font-size="10" fill="#44546a" text-anchor="middle">{label}</text>'
        return out
    # PC zone
    s.append('<rect x="10" y="10" width="680" height="330" rx="10" fill="none" stroke="#b4c0cf" stroke-dasharray="6 4"/>')
    s.append('<text x="22" y="30" font-size="11" fill="#6b7a8c" font-weight="600">PC DE SURVEILLANCE (Windows)</text>')
    s.append(box(30, 60, 150, 56, "Webcam USB", "flux vidéo"))
    s.append(box(250, 50, 200, 76, "Détecteur YOLO11n", "détection + capture JPEG", hl=True))
    s.append(box(250, 180, 200, 56, "Broker MQTT", "EMQX Cloud, TLS 8883"))
    s.append(box(250, 270, 200, 56, "Subscriber", "monitoring/subscriber.py"))
    s.append(box(500, 270, 170, 56, "Base SQLite", "examguard.db"))
    s.append(box(500, 160, 170, 76, "Site web (Flask)", "vidéo en direct, port 8080"))
    s.append(arrow(180, 88, 250, 88, "images", 215, 80))
    s.append(arrow(350, 126, 350, 180, "alerte JSON, QoS 1", 420, 158))
    s.append(arrow(350, 236, 350, 270))
    s.append(arrow(450, 298, 500, 298, "INSERT", 475, 290))
    s.append(arrow(585, 270, 585, 236, "lecture", 615, 256))
    s.append(arrow(450, 90, 585, 160, "flux MJPEG (8081)", 560, 112, dash=True))
    # Colab
    s.append('<rect x="10" y="360" width="680" height="100" rx="10" fill="none" stroke="#b4c0cf" stroke-dasharray="6 4"/>')
    s.append('<text x="22" y="380" font-size="11" fill="#6b7a8c" font-weight="600">ENTRAÎNEMENT (hors ligne)</text>')
    s.append(box(380, 392, 290, 54, "Google Colab", "fine-tuning, GPU Tesla T4"))
    s.append(box(150, 392, 130, 54, "Modèle .pt", "examguard_best.pt"))
    s.append(arrow(380, 419, 280, 419))
    s.append('<polyline points="215,392 215,112 248,112" fill="none" stroke="#44546a" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#ar)"/>')
    s.append('<text x="207" y="250" font-size="10" fill="#44546a" text-anchor="end">copie dans models/</text>')
    s.append('</svg>')
    return "".join(s)

def table(head, rows, cls=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

def c(t):
    return f"<code>{t}</code>"

alert_json = html.escape('''{
  "device_id": "pc-helmi",
  "system": "ExamGuard IoT",
  "event": "unauthorized_object",
  "object": "cell phone",
  "confidence": 0.82,
  "location": "salle_examen",
  "capture_path": "captures/examguard/cell_phone_20261211_130602_640945.jpg",
  "timestamp": "2026-12-11T13:06:02.640945"
}''')

toc = ["Résumé", "Introduction et contexte", "Objectifs et cahier des charges", "Architecture du système",
       "Module d'intelligence artificielle", "Communication MQTT", "Stockage et site web de supervision",
       "Résultats et validation", "Limites et perspectives", "Conclusion", "Annexe : installation et lancement"]
toc_html = "".join(f'<li><a href="#s{i}">{t}</a></li>' for i, t in enumerate(toc))

css = f"""
@page {{ size: A4; margin: 24mm 22mm 24mm 22mm;
  @bottom-center {{ content: counter(page); font: 9pt 'Segoe UI', Arial, sans-serif; color: #666; }}
  @bottom-left {{ content: "ExamGuard IoT"; font: 9pt 'Segoe UI', Arial, sans-serif; color: #666; }}
  @bottom-right {{ content: "Master MP2L"; font: 9pt 'Segoe UI', Arial, sans-serif; color: #666; }} }}
@page :first {{ margin: 0; @bottom-center {{content: none}} @bottom-left {{content: none}} @bottom-right {{content: none}} }}
* {{ box-sizing: border-box; }}
body {{ font-family: Georgia, 'Times New Roman', serif; font-size: 11pt; line-height: 1.5; color: #1c1c1c; margin: 0; counter-reset: sec; }}
h1, h2, h3, .sans {{ font-family: 'Segoe UI', Calibri, Arial, sans-serif; }}
h1 {{ color: {A}; font-size: 20pt; margin: 0 0 12pt; padding-bottom: 6pt; border-bottom: 2px solid {A}; break-after: avoid; }}
h1.num {{ counter-increment: sec; counter-reset: sub; }}
h1.num::before {{ content: counter(sec) ". "; }}
h2 {{ color: {A}; font-size: 13.5pt; margin: 18pt 0 6pt; counter-increment: sub; break-after: avoid; }}
h2.num::before {{ content: counter(sec) "." counter(sub) " "; }}
p {{ margin: 0 0 8pt; text-align: justify; hyphens: auto; }}
.page {{ break-before: page; }}
.cover {{ height: 297mm; width: 210mm; position: relative; background: #fff; overflow: hidden; break-after: page; }}
.cover .band {{ position: absolute; left: 0; top: 0; bottom: 0; width: 16mm; background: {A}; }}
.cover .inner {{ position: absolute; left: 34mm; right: 24mm; top: 62mm; }}
.cover .kicker {{ font-family: 'Segoe UI', Arial, sans-serif; letter-spacing: 3px; text-transform: uppercase; color: {A}; font-size: 11pt; font-weight: 600; }}
.cover h1.title {{ font-size: 46pt; border: none; margin: 14pt 0 10pt; padding: 0; color: {A}; line-height: 1.05; counter-increment: none; }}
.cover .rule {{ width: 70mm; height: 3px; background: {A}; margin: 10pt 0 16pt; }}
.cover .sub {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 16pt; line-height: 1.35; color: #2b3a4a; max-width: 130mm; }}
.cover .type {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 13pt; margin-top: 50mm; color: #1c1c1c; }}
.cover .type b {{ color: {A}; }}
.cover .meta {{ position: absolute; left: 34mm; bottom: 28mm; font-family: 'Segoe UI', Arial, sans-serif; font-size: 12pt; line-height: 1.9; }}
.cover .meta .date {{ color: {A}; font-weight: 600; margin-top: 6pt; }}
.toc {{ list-style: none; counter-reset: t; padding: 0; margin: 14pt 0 0; font-family: 'Segoe UI', Arial, sans-serif; }}
.toc li {{ counter-increment: t; padding: 7pt 0; border-bottom: 1px dotted #aab7c4; font-size: 12pt; }}
.toc li::before {{ content: counter(t, decimal-leading-zero); color: {A}; font-weight: 700; display: inline-block; width: 30pt; }}
.toc a {{ color: #1c1c1c; text-decoration: none; }}
table {{ border-collapse: collapse; width: 100%; margin: 8pt 0 12pt; font-family: 'Segoe UI', Arial, sans-serif; font-size: 9.5pt; line-height: 1.35; break-inside: avoid; }}
th {{ background: {A}; color: #fff; text-align: left; padding: 5pt 7pt; font-weight: 600; }}
td {{ padding: 4.5pt 7pt; border-bottom: 1px solid #d5dce4; vertical-align: top; }}
tbody tr:nth-child(even) td {{ background: #eef3f8; }}
table.num td:not(:first-child) {{ text-align: right; }}
table.num th:not(:first-child) {{ text-align: right; }}
table.num tr.total td {{ font-weight: 700; border-top: 2px solid {A}; }}
code {{ font-family: Consolas, 'Courier New', monospace; font-size: 9.2pt; background: #eef1f5; padding: 0 3px; border-radius: 2px; }}
pre {{ font-family: Consolas, 'Courier New', monospace; font-size: 8.8pt; line-height: 1.4; background: #f4f6f9; border: 1px solid #d3dae3; border-left: 4px solid {A}; padding: 8pt 10pt; margin: 8pt 0 12pt; break-inside: avoid; white-space: pre-wrap; word-break: break-all; }}
figure {{ margin: 12pt 0; text-align: center; break-inside: avoid; }}
figure svg, figure img {{ max-width: 100%; height: auto; }}
figure img {{ max-height: 95mm; border: 1px solid #ccd3dc; }}
figcaption {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 9.5pt; color: #44546a; margin-top: 5pt; }}
ul {{ margin: 0 0 8pt; padding-left: 18pt; }}
li {{ margin-bottom: 3pt; }}
.callout {{ background: #eef3f8; border-left: 4px solid {A}; padding: 8pt 12pt; margin: 10pt 0; break-inside: avoid; font-size: 10.5pt; }}
.kpis {{ display: flex; gap: 10pt; margin: 10pt 0 14pt; font-family: 'Segoe UI', Arial, sans-serif; break-inside: avoid; }}
.kpi {{ flex: 1; border: 1px solid #ccd6e2; border-top: 3px solid {A}; padding: 8pt 10pt; text-align: center; }}
.kpi b {{ display: block; font-size: 17pt; color: {A}; }}
.kpi span {{ font-size: 8.5pt; color: #44546a; }}
"""

def sec(i, title, body, new_page=True, num=True):
    cls = "page" if new_page else ""
    n = "num" if num else ""
    return f'<section class="{cls}" id="s{i}"><h1 class="{n}">{title}</h1>{body}</section>'

fig = [0]
def figure(inner, cap):
    fig[0] += 1
    return f'<figure>{inner}<figcaption><b>Figure {fig[0]} :</b> {cap}</figcaption></figure>'

resume = """<p>ExamGuard IoT détecte en temps réel les objets interdits dans une salle d'examen (téléphone, ordinateur, livre, écouteurs) avec une webcam et un modèle YOLO11n, puis envoie une alerte par MQTT, l'enregistre dans une base SQLite et l'affiche sur un site web avec la vidéo en direct.</p>
<p>Le modèle a été spécialisé (fine-tuning) sur Google Colab avec un dataset de 15&nbsp;489 images de surveillance d'examen. Sur le jeu de validation, il atteint un mAP50 de 0,932, contre un modèle COCO d'origine qui ne repérait un objet interdit que dans 4 images sur 128 testées.</p>
<p>La chaîne complète (webcam → MQTT → SQLite → tableau de bord) a été testée de bout en bout sur PC Windows, avec ou sans Docker.</p>
<div class="kpis"><div class="kpi"><b>0,932</b><span>mAP50 (validation)</span></div><div class="kpi"><b>15&nbsp;489</b><span>images du dataset</span></div><div class="kpi"><b>5,4 Mo</b><span>modèle YOLO11n</span></div><div class="kpi"><b>4 / 128</b><span>images détectées par le modèle COCO d'origine</span></div></div>"""

intro = """<p>Un surveillant ne peut pas voir chaque table d'une salle d'examen en permanence : un téléphone posé sur les genoux ou un livre ouvert sous la table passe facilement inaperçu.</p>
<p>ExamGuard IoT propose un capteur intelligent à bas coût : une simple webcam reliée à un PC analyse l'image en continu. Dès qu'un objet interdit apparaît, le système prévient le surveillant et garde une preuve (photo horodatée).</p>
<p>Le projet combine trois briques étudiées en IoT :</p>
<ul><li><b>Perception</b> : vision par ordinateur avec un réseau de neurones de détection d'objets (YOLO).</li>
<li><b>Communication</b> : protocole MQTT entre le capteur et le système de supervision.</li>
<li><b>Supervision</b> : stockage des événements et tableau de bord en temps réel.</li></ul>"""

obj = table(["Exigence", "Solution retenue"], [
    ["Détecter téléphone, ordinateur, livre, écouteurs en temps réel", "YOLO11n fine-tuné, seuil de confiance 0,35"],
    ["Fonctionner sans GPU sur un PC portable", "Modèle « nano » (5,4 Mo), PyTorch CPU"],
    ["Prévenir le surveillant immédiatement", "Alerte JSON publiée en MQTT, QoS 1"],
    ["Garder une preuve de chaque alerte", f"Capture JPEG horodatée dans {c('captures/examguard/')}"],
    ["Éviter les alertes en rafale", "Délai anti-répétition de 5 s par type d'objet"],
    ["Historique consultable", "Base SQLite + tableau de bord rafraîchi toutes les 2 s"],
    ["Signaler si le capteur est hors ligne", f"Topic {c('status')} avec message retenu online / offline"],
    ["Installation simple", "Deux scripts PowerShell : installation, puis démarrage"],
]) + f"<p>Les objets surveillés se règlent dans le fichier {c('.env')} ({c('FORBIDDEN_OBJECTS')}), sans modifier le code.</p>"

archi = "<p>Le détecteur publie chaque alerte sur le broker MQTT ; le subscriber l'enregistre dans SQLite et le tableau de bord la relit. Le modèle est entraîné à part sur Google Colab, puis copié sur le PC.</p>" + \
    figure(arch(), "Architecture d'ExamGuard IoT (7 composants). Le détecteur, mis en évidence, assure la détection et la capture JPEG.")

ia = f"""<h2 class="num">Choix du modèle</h2>
<p>YOLO11n (Ultralytics) détecte et localise plusieurs objets en un seul passage sur l'image. La version « nano » pèse 5,4 Mo et tourne en temps réel sur le processeur d'un PC portable, sans carte graphique.</p>
<p>Le modèle d'origine est entraîné sur COCO (80 classes, scènes de la vie courante). Testé sur 128 images COCO, il ne repérait un objet interdit au-dessus du seuil que dans 4 images : les téléphones et livres, petits et souvent partiellement cachés, lui échappent.</p>
<h2 class="num">Dataset</h2>
<p>Le modèle a donc été spécialisé sur le dataset <i>Online Proctoring System</i> (Project 2morrow Software Limited, licence CC BY 4.0), pris dans des conditions réelles d'examen.</p>
{table(["Split", "Images"], [["Entraînement", "12&nbsp;756"], ["Validation", "1&nbsp;822"], ["Test", "911"]], "num")}
<p>Classes : {c('cell phone')}, {c('book')}, {c('laptop')}, {c('headphones')}, {c('person')}, {c('tv')}. Les images sont redimensionnées en 640 × 640 et augmentées (retournement, rotation ±15°, saturation, luminosité, bruit). {c('person')} et {c('tv')} restent dans le modèle mais ne déclenchent pas d'alerte.</p>
<h2 class="num">Préparation</h2>
<p>Le script {c('prepare_roboflow.py')} renomme les classes vers les noms utilisés par ExamGuard (par exemple {c('headphone')} → {c('headphones')}, {c('phone')} ou {c('Mobile')} → {c('cell phone')}), fusionne les doublons et corrige les chemins du fichier {c('data.yaml')}.</p>
<h2 class="num" style="break-before: page; margin-top:0">Entraînement (fine-tuning)</h2>
<p>L'entraînement tourne gratuitement sur Google Colab (GPU NVIDIA Tesla T4, 15 Go).</p>
{table(["Paramètre", "Valeur"], [
 ["Modèle de départ", f"{c('yolo11n.pt')} (pré-entraîné COCO)"],
 ["Époques", "30 (arrêt anticipé si 15 époques sans progrès)"],
 ["Taille d'image", "640 × 640"], ["Batch", "32"],
 ["Optimiseur", "AdamW, lr = 0,001 (choix automatique)"],
 ["Durée d'une époque", "environ 3 min"]])}
<p>Le meilleur modèle est exporté sous {c('examguard_best.pt')}, copié dans {c('models/')} et chargé automatiquement par le détecteur.</p>"""

mqtt = f"""<p>Le détecteur et la supervision ne se parlent jamais directement : ils passent par un broker MQTT, ce qui permet d'ajouter d'autres capteurs ou d'autres abonnés (téléphone du surveillant, serveur) sans toucher au détecteur.</p>
{table(["Topic", "Sens", "QoS", "Retenu", "Contenu"], [
 [c('mp2l/helmi/examguard/alert'), "détecteur → abonnés", "1", "non", "Une alerte par objet interdit"],
 [c('mp2l/helmi/examguard/status'), "détecteur → abonnés", "1", "oui", f"{c('online')} au démarrage, {c('offline')} à l'arrêt"]])}
<p>QoS 1 garantit qu'une alerte arrive au moins une fois, même après une coupure courte. Le message {c('status')} est retenu : un abonné qui se connecte plus tard connaît tout de suite l'état du capteur.</p>
<p>Exemple d'alerte publiée :</p>
<pre>{alert_json}</pre>
<h2 class="num">Broker</h2>
<p>Le déploiement utilise <b>EMQX Cloud Serverless</b> (Europe, région eu-central-1), accessible en TLS sur le port 8883 avec identifiants ({c('MQTT_TLS=true')}). Un broker local reste possible ; le choix se fait dans {c('.env')} sans changer le code :</p>
<ul><li>Broker cloud (EMQX Cloud Serverless, déploiement retenu ; HiveMQ Cloud possible) : port 8883, TLS et identifiants ({c('MQTT_TLS=true')}).</li>
<li>HiveMQ CE dans Docker (port 1883), lancé automatiquement si Docker Desktop tourne.</li>
<li>Broker Python intégré ({c('amqtt')}), lancé automatiquement quand Docker n'est pas disponible.</li></ul>"""

web_extra = ""
stock = f"""<h2 class="num">Base SQLite</h2>
<p>Le programme {c('monitoring/subscriber.py')} s'abonne au topic {c('alert')}, vérifie chaque message (champs obligatoires, JSON valide) et l'enregistre dans {c('database/examguard.db')}.</p>
{table(["Colonne", "Type", "Rôle"], [
 [c('id'), "INTEGER", "Clé auto-incrémentée"], [c('device_id'), "TEXT", "PC / caméra qui a détecté"],
 [c('object_name'), "TEXT", "Objet interdit"], [c('confidence'), "REAL", "Confiance du modèle (0 à 1)"],
 [c('location'), "TEXT", "Salle"], [c('capture_path'), "TEXT", "Chemin de la photo"],
 [c('detected_at'), "TEXT", "Date et heure ISO 8601"],
 [f"{c('mqtt_topic')}, {c('mqtt_qos')}", "TEXT, INTEGER", "Traçabilité du message"]])}
<p>SQLite ne demande aucun serveur : la base est un simple fichier, adapté à un poste de surveillance unique.</p>
<h2 class="num">Site web de supervision</h2>
<p>{c('monitoring/web_dashboard.py')} (Flask) sert la page de démonstration sur le port 8080, accessible depuis le PC ({c('http://127.0.0.1:8080')}) ou depuis un téléphone du même réseau Wi-Fi. La page affiche :</p>
<ul><li>la vidéo en direct de la caméra, objets interdits encadrés en rouge (flux MJPEG publié par le détecteur sur le port 8081) ;</li>
<li>un bandeau rouge « ALERTE : téléphone détecté » et un bip sonore à chaque nouvelle alerte ;</li>
<li>l'état du capteur (en ligne / hors ligne, lu sur le topic {c('status')}) ;</li>
<li>des compteurs par objet, la dernière capture et l'historique des alertes avec miniatures.</li></ul>
<p>La page interroge le serveur chaque seconde ; les photos sont servies depuis {c('captures/examguard/')}.</p>"""

res = f"""<h2 class="num">Tests de bout en bout</h2>
<p>Chaque maillon a été testé sur un PC Windows 11 (Python 3.14, sans Docker, broker Python intégré).</p>
{table(["Test", "Résultat"], [
 [f"Installation par {c('1_INSTALL.ps1')}", "Réussie, les 4 classes surveillées sont trouvées dans le modèle"],
 [f"Fausse alerte ({c('tests/publisher.py laptop')}) → subscriber → SQLite", "Alerte reçue, ligne enregistrée"],
 ["Détecteur sur une image contenant un sac à dos", "Sac détecté (confiance 0,46), capture JPEG enregistrée, alerte reçue en MQTT"],
 [f"Démarrage complet par {c('2_START_DEMO.ps1 -Source …')}", "4 fenêtres ouvertes, 2 alertes enregistrées en 25 s (délai anti-répétition de 5 s respecté)"],
 ["Préparation d'un export Roboflow aux classes mal nommées", f"{c('Mobile')} et {c('phone')} fusionnés en {c('cell phone')}, entraînement d'essai réussi"]])}
{figure('<img src="img/detection.jpg" alt="Détection">', "Exemple de détection du modèle fine-tuné sur l'image de test <code>samples/test_book.jpg</code> (seuil de confiance 0,35) : le livre est localisé et étiqueté.")}
<h2 class="num">Entraînement du modèle</h2>
<p>Après 30 époques (environ 1 h 40 sur GPU T4), le modèle atteint un mAP50 de 0,932 et un mAP50-95 de 0,619 sur les 1&nbsp;801 images de validation. Le mAP50 est passé de 0,57 après la première époque à 0,85 à la dixième, puis s'est stabilisé autour de 0,93.</p>
{figure(line_chart(), "Évolution du mAP50 et du mAP50-95 sur le jeu de validation au cours des 30 époques d'entraînement.")}
{table(["Classe", "Images", "Précision", "Rappel", "mAP50", "mAP50-95"], [
 ["Livre (<code>book</code>)", "204", "0,900", "0,966", "0,947", "0,640"],
 ["Téléphone (<code>cell phone</code>)", "660", "0,915", "0,937", "0,939", "0,530"],
 ["Ordinateur (<code>laptop</code>)", "125", "0,897", "0,897", "0,927", "0,614"],
 ["Écouteurs (<code>headphones</code>)", "102", "0,851", "0,808", "0,841", "0,372"],
 ["Personne (<code>person</code>)", "1&nbsp;790", "0,961", "0,966", "0,978", "0,719"],
 ["Télévision (<code>tv</code>)", "217", "0,945", "0,991", "0,960", "0,841"],
 ["Toutes classes", "1&nbsp;801", "0,912", "0,927", "0,932", "0,619"]]).replace("<tr><td>Toutes", '<tr class="total"><td>Toutes').replace('<table class="">', '<table class="num">')}
{figure(bar_chart(), "mAP50 final par classe (meilleur modèle). Les quatre classes qui déclenchent une alerte sont en bleu.")}
<p>Les écouteurs sont la classe la plus difficile (petits, souvent partiellement cachés, 102 images seulement). Le temps d'inférence est de 2,9 ms par image sur GPU ; sur le processeur du PC, la détection reste fluide en temps réel.</p>"""

lim = table(["Limite actuelle", "Amélioration possible"], [
 ["Une seule caméra, un seul angle : un objet caché sous la table reste invisible", f"Plusieurs caméras (une par rangée), chacune avec son {c('DEVICE_ID')} sur le même broker"],
 ["Le modèle détecte un objet, pas une intention (un téléphone rangé dans un sac déclenche aussi une alerte)", f"Associer l'objet à la personne la plus proche (classe {c('person')} déjà présente) et suivre la durée de présence"],
 ["Le dataset ne contient pas de sacs à dos : le modèle fine-tuné ne détecte pas les sacs à dos", "Ajouter quelques centaines d'images annotées de sacs, puis ré-entraîner sur Colab"],
 ["Images du dataset différentes de la vraie salle (lumière, angle)", "Ajouter des photos prises avec la webcam de la salle, annotées sur Roboflow"],
 ["Site web accessible seulement sur le réseau local", "Héberger la page en ligne, abonnée au broker cloud (MQTT sur WebSocket, port 8084)"],
 ["Broker local sans authentification", "Broker cloud avec TLS et identifiants, déjà pris en charge par la configuration"],
 ["Vie privée : des photos d'étudiants sont stockées", "Flouter les visages sur les captures et définir une durée de conservation"]])

concl = """<p>ExamGuard IoT montre qu'une webcam ordinaire et un PC portable suffisent pour surveiller automatiquement une salle d'examen : la détection tourne en temps réel sur le processeur, chaque alerte arrive par MQTT avec sa photo de preuve et reste consultable dans l'historique.</p>
<p>Le fine-tuning sur un dataset spécialisé a été l'étape décisive : le modèle générique ratait la plupart des téléphones et livres, le modèle spécialisé les détecte de façon fiable, pour un coût nul grâce au GPU gratuit de Google Colab.</p>
<p>L'architecture par broker rend le système extensible : ajouter une caméra, un tableau de bord web ou une notification sur téléphone ne demande qu'un nouvel abonné ou un nouveau publieur, sans modifier les autres composants.</p>"""

annexe = f"""<p><b>Prérequis :</b> Windows, Python 3.10 ou plus récent (testé avec 3.14), une webcam. Docker est facultatif.</p>
<p><b>1. Installation</b> (une fois, environ 10 min) : crée l'environnement Python, installe PyTorch CPU, Ultralytics, OpenCV, paho-mqtt, amqtt, et crée le fichier {c('.env')}.</p>
<pre>powershell -ExecutionPolicy Bypass -File scripts\\1_INSTALL.ps1</pre>
<p><b>2. Démarrage :</b> ouvre le broker local (si besoin), le subscriber, le site web et le détecteur, puis le navigateur sur {c('http://127.0.0.1:8080')}. Ctrl+C dans la fenêtre Détecteur pour arrêter.</p>
<pre>powershell -ExecutionPolicy Bypass -File scripts\\2_START_DEMO.ps1</pre>
<p><b>3. Sans webcam :</b> {c('-Source samples\\test_backpack.jpg')} (image ou vidéo). Autre webcam : {c('-Camera 1')}.</p>
<p><b>4. Modèle fine-tuné :</b> placer {c('examguard_best.pt')} dans {c('models\\')} ; il est chargé automatiquement.</p>
{table(["Dossier", "Contenu"], [
 [c('config.py'), f"Lecture de {c('.env')}, chemins, client MQTT (TLS, identifiants)"],
 [c('detector/'), "Détecteur principal + tests caméra et YOLO"],
 [c('monitoring/'), "Subscriber MQTT → SQLite, site web (Flask), historique en console"],
 [c('broker/'), "Broker MQTT Python de secours"],
 [c('training/'), "Notebook Colab, préparation des datasets Roboflow et COCO"],
 [c('tests/'), "Publisher et subscriber MQTT de test"]])}"""

cover = """<div class="cover"><div class="band"></div><div class="inner">
<div class="kicker">Master MP2L</div>
<h1 class="title">ExamGuard IoT</h1><div class="rule"></div>
<div class="sub">Surveillance intelligente des salles d'examen par vision artificielle et MQTT</div>
<div class="type"><b>Rapport de projet</b> — Mini-projet IoT</div></div>
<div class="meta"><div>Réalisé par : ____________</div><div>Encadré par : ____________</div><div class="date">Décembre 2026</div></div></div>"""

sections = [resume, intro, obj, archi, ia, mqtt, stock, res, lim, concl, annexe]
body = cover
body += f'<section><h1>Table des matières</h1><ol class="toc">{toc_html}</ol></section>'
for i, (t, b) in enumerate(zip(toc, sections)):
    body += sec(i, t, b, new_page=(i not in (1, 2, 9)), num=(i != 0 and True)).replace('<h1 class="num">', '<h1 class="num">') if i else sec(i, t, b, True, False)
doc = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>ExamGuard IoT - Rapport de projet</title><style>{css}</style></head><body>{body}</body></html>'
open(OUT, "w", encoding="utf-8").write(doc)
print("ok", len(doc))


