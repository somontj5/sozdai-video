"""Сборка рилса 1080x1920. Запуск: python3 make.py prep | stills t1 t2 .. | all
Записи экрана: REC_DIR (по умолчанию /home/user/uploaded_files), в репозиторий не входят."""
import os, sys, glob, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

R = os.path.dirname(os.path.abspath(__file__))
B = f'{R}/build'
REC = os.environ.get('REC_DIR', '/home/user/uploaded_files')
W, H, FPS, SR = 1080, 1920, 30, 44100
cv2.setNumThreads(1)

# ---------------- тайминги и субтитры (слова: начало конец текст) ----------------
SUBS = [
 "0 .74 Создаю|.74 1 мод|1 1.24 для|1.24 2.1 Майнкрафт.|2.2 2.46 День|2.46 3.2 первый.|3.45 4.18 Из арсенала|4.18 4.6 у меня|4.6 5.12 старый|5.12 6.26 Redmi 9C|6.26 6.58 и|6.58 7.4 Claude Code.|7.6 7.84 И|7.84 8.36 этим|8.36 8.94 я|8.94 9.52 собираюсь|9.52 10.04 сделать|10.04 10.8 мод.",
 "0 .64 Вчера я|.64 1.4 посмотрел,|1.42 1.5 как|1.5 2.32 Лололошка|2.32 2.96 создаёт|2.96 3.38 свои|3.38 3.74 моды|3.74 4.06 и|4.06 4.46 играет|4.46 5.1 в них.|5.32 6.1 Подумал:|6.18 6.66 а я|6.66 6.92 чем|6.92 7.7 хуже?",
 "0 .56 Идея|.56 1.3 такая:|1.46 1.54 два|1.54 2.34 бизнесмена|2.34 2.96 открывают|2.96 3.54 компании|3.54 3.86 по|3.86 4.46 обучению|4.46 5.3 ИИ.|5.58 5.88 Выжить|5.88 6.08 на|6.08 6.54 рынке|6.54 7.08 должен|7.08 8.3 сильнейший.",
 "0 .78 Мы с Claude|.78 1.42 составили|1.42 1.74 план|1.74 2.02 и|2.02 2.48 сыграли|2.48 2.98 партию|2.98 3.34 прямо|3.34 4.3 текстом.|4.62 4.76 Десять|4.76 5.3 ходов|5.3 5.7 и|5.7 6.4 ничья:|6.66 7.04 70|7.04 7.34 на|7.34 8.4 70!|8.56 8.74 Мне|8.74 9.64 чертовски|9.64 10.7 понравилось.",
 "0 .92 Первое,|.92 1.08 что|1.08 1.56 появилось|1.56 1.78 в|1.78 2.22 моде, —|2.22 2.78 это|2.78 3.34 терминал|3.34 4.3 компании.|4.58 5.02 Сервер|5.02 5.3 за|5.3 5.92 четыре|5.92 6.44 монеты|6.44 7.1 даёт|7.1 8.1 мощность.|8.28 8.82 Обучение|8.82 9.16 за|9.16 9.56 две|9.56 10.7 монеты|10.88 11.32 повышает|11.32 11.82 уровень|11.82 12.7 модели.",
 "0 .6 Выпуск|.6 1.06 модели|1.06 1.66 приносит|1.66 2.22 клиентов|2.22 2.46 и|2.46 3.2 деньги.|3.38 3.48 А|3.48 3.8 если|3.8 4.38 денег|4.38 5.1 нет,|5.24 5.48 идёшь|5.48 5.7 на|5.7 6.7 подработку.",
 "0 .56 Дальше|.56 1.22 случайные|1.22 2.2 события,|2.3 2.74 аукцион|2.74 3.04 за|3.04 3.4 редкие|3.4 3.88 чипы|3.88 4.14 и|4.14 4.84 переманивание|4.84 6.1 программистов.|6.2 7.1 Представь:|7.18 7.3 ты|7.3 7.74 обучил|7.74 8.45 модель,|8.55 8.66 а|8.66 8.94 твоего|8.94 9.84 программиста|9.84 11 увели…",
 "0 .58 Какую|.58 1.26 подлянку|1.26 1.68 можно|1.68 2.22 устроить|2.22 3.4 конкуренту?|3.78 4.04 Напиши|4.04 4.12 в|4.12 4.82 комментах,|4.82 5.72 лучшую|5.72 6.6 идею|6.82 7.24 добавлю|7.24 7.42 во|7.42 7.88 вторую|7.88 8.26 серию|8.26 8.5 с|8.5 8.88 твоим|8.88 9.8 ником.|10.1 10.96 Подписывайся,|11.06 11.32 чтобы|11.32 11.54 не|11.54 12.4 пропустить!",
]
SUBS = [[(float(a), float(b), t) for a, b, t in (x.split(' ', 2) for x in s.split('|'))] for s in SUBS]
# длина сцены = конец последнего слова + пауза (не длиннее файла)
def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
D = [min(dur(f'{R}/src/voice/v{i+1}.mp3'), s[-1][1] + .15) for i, s in enumerate(SUBS)]
D[-1] = dur(f'{R}/src/voice/v8.mp3') + 1.4
S = [sum(D[:i]) for i in range(8)]
TOTAL = sum(D)
NF = int(round(TOTAL * FPS))

def prep():
    os.makedirs(f'{B}/chat', exist_ok=True); os.makedirs(f'{B}/game', exist_ok=True)
    chat = glob.glob(f'{REC}/*09-25-59*.mp4')[0]; game = glob.glob(f'{REC}/*14-51-05*.mp4')[0]
    def ex(src, ss, t, speed, out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(t), '-i', src, '-vf',
                        f'setpts=PTS/{speed},fps=30', '-q:v', '2', out], check=True)
    ex(chat, 3, 66, 18, f'{B}/chat/type_%04d.jpg')     # набор запроса, ускорено
    ex(chat, 80.5, 4.4, 1, f'{B}/chat/plan_%04d.jpg')  # ответ с планом
    ex(game, 2, 12, 1.5, f'{B}/game/walk_%04d.jpg')
    for n, t in (('menu', 18), ('job', 26)):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', game, '-frames:v', '1', f'{B}/game/{n}.png'], check=True)

# ---------------- базовые функции ----------------
def clip01(u): return min(1.0, max(0.0, u))
def io(u): u = clip01(u); return u * u * (3 - 2 * u)
def out3(u): u = clip01(u); return 1 - (1 - u) ** 3
def back(u): u = clip01(u); return 1 + 2.9 * (u - 1) ** 3 + 1.9 * (u - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u

_img = {}
def img(path):
    if path not in _img:
        if len(_img) > 40: _img.clear()
        _img[path] = cv2.imread(path if path.startswith('/') else f'{R}/{path}')
    return _img[path]

def view(src, cx, cy, vw, w=W, h=H):
    """окно шириной vw (в пикселях источника) с центром cx,cy -> w x h"""
    s = w / vw
    vh = h / s
    cx = min(max(cx, vw / 2), src.shape[1] - vw / 2) if vw <= src.shape[1] else src.shape[1] / 2
    cy = min(max(cy, vh / 2), src.shape[0] - vh / 2) if vh <= src.shape[0] else src.shape[0] / 2
    M = np.float32([[s, 0, w / 2 - s * cx], [0, s, h / 2 - s * cy]])
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def cover(src, z=1.0, fx=.5, fy=.5):
    """на весь кадр; fx,fy — неподвижная точка зума (0..1)"""
    s = max(W / src.shape[1], H / src.shape[0]) * z
    M = np.float32([[s, 0, (W - s * src.shape[1]) * fx], [0, s, (H - s * src.shape[0]) * fy]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def gen(name, t, d, z0=1.0, z1=1.07):
    # зум от правого нижнего угла: метка генератора остаётся в кадре
    return cover(img(f'src/gen_{name}.jpg'), lerp(z0, z1, t / d), 1.0, 1.0)

def blurbg(src, k=.38):
    sm = cv2.resize(cover(src), (135, 240), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 5)
    return (cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC) * k).astype(np.uint8)

def paste(cv, rgba, cx, cy, sc=1.0, rot=0.0, alpha=1.0):
    if sc <= .01 or alpha <= .01: return
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    c = np.array([[0, 0], [w, 0], [w, h], [0, h]]) @ M[:, :2].T + M[:, 2]
    x0, y0 = np.maximum(np.floor(c.min(0)).astype(int), 0)
    x1 = min(int(c[:, 0].max()) + 2, W); y1 = min(int(c[:, 1].max()) + 2, H)
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0
    p = cv2.warpAffine(rgba, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    a = p[..., 3:4].astype(np.float32) / 255 * alpha
    roi = cv[y0:y1, x0:x1]
    roi[:] = (roi * (1 - a) + p[..., :3] * a).astype(np.uint8)

def rounded(src, rad=36, border=8, col=(255, 255, 255)):
    h, w = src.shape[:2]; b = border
    im = Image.new('RGBA', (w + 2 * b + 60, h + 2 * b + 60), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([30, 44, 30 + w + 2 * b, 44 + h + 2 * b], rad + b, fill=150)
    sh = Image.fromarray(cv2.GaussianBlur(np.array(sh), (0, 0), 14))
    im.putalpha(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, 30 + w + 2 * b, 30 + h + 2 * b], rad + b, fill=col[::-1] + (255,))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=255)
    im.paste(Image.fromarray(src[..., ::-1]), (30 + b, 30 + b), m)
    return np.array(im)[..., [2, 1, 0, 3]].copy()

_font = {}
def font(size, name='Montserrat', weight=900):
    k = (size, name, weight)
    if k not in _font:
        f = ImageFont.truetype(f'{R}/fonts/{name}.ttf', size); f.set_variation_by_axes([weight]); _font[k] = f
    return _font[k]

_txt = {}
def text(s, size, color=(255, 255, 255), plate=None, stroke=None, name='Unbounded', maxw=1000):
    """RGBA-наклейка с текстом; цвета в RGB"""
    k = (s, size, color, plate, stroke, name)
    if k not in _txt:
        while font(size, name).getlength(s) > maxw - 80: size -= 2
        f = font(size, name); st = max(4, size // 9) if stroke is None else stroke
        bb = f.getbbox(s, stroke_width=st)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]; px, py = (36, 26) if plate else (8, 8)
        im = Image.new('RGBA', (tw + 2 * px, th + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if plate: d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 30, fill=plate + (255,))
        d.text((px - bb[0], py - bb[1]), s, font=f, fill=color + (255,),
               stroke_width=0 if plate else st, stroke_fill=(10, 12, 20, 255))
        _txt[k] = np.array(im)[..., [2, 1, 0, 3]].copy()
    return _txt[k]

def sticker(cv, s, x, y, size, t, t0, t1=1e9, rot=0.0, **k):
    if t < t0 or t > t1: return
    paste(cv, text(s, size, **k), x, y, back((t - t0) / .35) * (1 - io((t - t1 + .15) / .15)), rot)

YELLOW, DARK, CORAL, GREEN, BLUE = (255, 214, 10), (14, 16, 24), (217, 119, 87), (46, 204, 113), (52, 120, 246)

_logo = []
def logo():
    if not _logo:
        a = img('src/claude.png'); d = np.linalg.norm(a.astype(np.float32) - 128, axis=2)
        al = (np.clip((d - 18) / 50, 0, 1) * 255).astype(np.uint8)
        col = np.full_like(a, (87, 120, 218))
        _logo.append(cv2.resize(np.dstack([col, al]), (400, 400), interpolation=cv2.INTER_AREA))
    return _logo[0]

_cache = {}
def cached(k, f):
    if k not in _cache: _cache[k] = f()
    return _cache[k]

def seq(folder, prefix, i):
    n = cached((folder, prefix), lambda: len(glob.glob(f'{B}/{folder}/{prefix}_*.jpg')))
    return img(f'{B}/{folder}/{prefix}_{min(max(int(i), 0), n - 1) + 1:04d}.jpg')

def phone(cv, frame, cx, cy, h, rot=0.0, sc=1.0):
    crop = frame[50:1360]  # без статус-бара и кнопок навигации
    w = int(h * crop.shape[1] / crop.shape[0])
    paste(cv, rounded(cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA), 44, 12, (40, 40, 48)), cx, cy, sc, rot)

# ---------------- сцены ----------------
def s1(t, d):
    if t < 3.4:
        cv = gen('dev', t, 3.4, 1.0, 1.12)
        sticker(cv, 'СОЗДАЮ МОД', 540, 300, 80, t, 0)
        sticker(cv, 'ДЕНЬ 1', 540, 460, 130, t, 2.2, plate=YELLOW, color=DARK, rot=4)
    elif t < 7.5:
        u = t - 3.4
        cv = blurbg(img('src/gen_dev.jpg'), .3)
        card = cached('redmi', lambda: rounded(cv2.resize(img('src/redmi.jpg'), (660, 880), interpolation=cv2.INTER_LANCZOS4), 40, 10))
        k = io((t - 6.4) / .5)
        paste(cv, card, lerp(540, 330, k), 800 + 8 * np.sin(u * 2), back(u / .5) * lerp(1.08, .8, k) * (1 + .02 * u), lerp(-3, -7, k))
        if t >= 6.45:
            paste(cv, logo(), 790, 870, back((t - 6.45) / .45) * .95, -40 * (t - 6.45))
            sticker(cv, 'Claude Code', 760, 1120, 50, t, 6.6, plate=CORAL, rot=-4)
            sticker(cv, '+', 585, 770, 130, t, 6.5)
        sticker(cv, 'АРСЕНАЛ:', 540, 185, 84, t, 3.5, color=YELLOW)
    else:
        u = t - 7.5
        cv = blurbg(img('src/academy.jpg'), .35)
        phone(cv, seq('chat', 'type', u * FPS), 540, 790, 1100, -2, back(u / .45) * (1 + .03 * u))
        sticker(cv, 'СДЕЛАЮ МОД!', 540, 165, 72, t, 9.5, plate=YELLOW, color=DARK, rot=-3)
    return cv

def s2(t, d):
    if t < 5.2:
        cv = gen('watch', t, 5.2, 1.0, 1.14)
        sticker(cv, 'ВЧЕРА…', 540, 290, 96, t, .05)
        sticker(cv, 'чужие моды', 540, 440, 56, t, 2.9, plate=DARK, rot=-3)
    else:
        u = t - 5.2
        cv = gen('dev', u, d - 5.2, 1.25, 1.12)
        sticker(cv, 'А Я ЧЕМ', 540, 300, 100, t, 5.9, rot=3)
        sticker(cv, 'ХУЖЕ?', 540, 470, 150, t, 6.8, plate=YELLOW, color=DARK, rot=-4)
    return cv

def pan(path, keys, t, win=(W, 1300), top=230, bgk=.3):
    """камера по ключам (t, cx, cy, vw) внутри окна поверх размытого фона"""
    src = img(path)
    i = max([j for j, k in enumerate(keys) if k[0] <= t] or [0])
    a = keys[i]; b = keys[min(i + 1, len(keys) - 1)]
    u = io((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 0
    cx, cy, vw = (lerp(a[j], b[j], u) for j in (1, 2, 3))
    cv = cached(('bg', path, bgk), lambda: blurbg(src, bgk)).copy()
    paste(cv, rounded(view(src, cx, cy, vw, win[0] - 40, win[1]), 36, 6), W / 2, top + win[1] / 2)
    return cv

def s3(t, d):
    keys = [(0, 512, 512, 850), (1.3, 512, 512, 790), (1.9, 270, 380, 480), (2.7, 260, 390, 450),
            (3.2, 760, 390, 480), (4.6, 770, 400, 440), (5.5, 512, 512, 850), (d, 512, 500, 700)]
    cv = pan('src/academy.jpg', keys, t)
    sticker(cv, '2 БИЗНЕСМЕНА', 540, 150, 68, t, 1.45, 5.45, color=YELLOW)
    sticker(cv, 'ALPHA', 300, 300, 56, t, 2.0, 3.0, plate=BLUE, rot=-5)
    sticker(cv, 'SIGMA', 780, 300, 56, t, 3.3, 5.0, plate=YELLOW, color=DARK, rot=5)
    sticker(cv, 'ВЫЖИВЕТ', 540, 135, 80, t, 5.6)
    sticker(cv, 'СИЛЬНЕЙШИЙ', 540, 260, 80, t, 7.05, plate=(230, 57, 70), rot=-3)
    return cv

def s4(t, d):
    cv = blurbg(img('src/gen_dev.jpg'), .28)
    if t < 4.45:
        if t < 2.0:
            fr = seq('chat', 'type', (3.0 + t * .75) * FPS)
        else:
            fr = seq('chat', 'plan', (t - 2.0) * FPS * 1.6)
        z = io((t - 2.3) / .8)
        phone(cv, fr, 540, lerp(820, 790, z), 1180, 0, back(t / .4) * lerp(1.0, 1.22, z))
        sticker(cv, 'ПЛАН + ПАРТИЯ ТЕКСТОМ', 540, 150, 48, t, 1.45, plate=CORAL)
    else:
        turn = int(min(10, 1 + max(0, t - 4.45) / .11))
        a = int(round(70 * out3((t - 5.6) / 1.1)))
        paste(cv, logo(), 540, 310, back((t - 4.45) / .4) * .62, 25 * t)
        sticker(cv, f'ХОД {turn}/10', 540, 560, 82, t, 4.5, plate=DARK)
        for x, name, col, t0 in ((290, 'ALPHA', BLUE, 5.3), (790, 'SIGMA', CORAL, 5.45)):
            sticker(cv, name, x, 760, 52, t, t0, plate=col)
            sticker(cv, str(a), x, 960, 190, t, t0 + .2, color=YELLOW)
        sticker(cv, ':', 540, 940, 150, t, 5.6)
        sticker(cv, 'НИЧЬЯ!', 540, 1160, 130, t, 5.75, plate=YELLOW, color=DARK, rot=-5)
    return cv

# терминал: область диалога на кадре 1600x720
DLG = (462, 58, 1138, 660)
def terminal(t, name, box=None, z=1.0, fy=360, boxt=0.0):
    src = img(f'{B}/game/{name}.png')
    cv = cached(('tbg', name), lambda: blurbg(src[:, 400:1200], .45)).copy()
    x0, y0, x1, y1 = DLG
    crop = src[y0:y1, x0:x1].copy()
    big = cv2.resize(crop, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LANCZOS4)
    big = cv2.addWeighted(big, 1.5, cv2.GaussianBlur(big, (0, 0), 1.5), -.5, 0)
    if box is not None:
        a, b = int((box - 44 - y0) * 1.5), int((box + 44 - y0) * 1.5)
        th = int(9 + 4 * np.sin(boxt * 9))
        cv2.rectangle(big, (50, a), (big.shape[1] - 50, b), (10, 214, 255), th, cv2.LINE_AA)
    view_h = big.shape[0]
    cy = (fy - y0) * 1.5
    M = np.float32([[z, 0, big.shape[1] / 2 * (1 - z)], [0, z, view_h / 2 - z * lerp(view_h / 2, cy, clip01((z - 1) * 5))]])
    zz = cv2.warpAffine(big, M, (big.shape[1], view_h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    paste(cv, cached(('rk', name, int(t * FPS)), lambda: rounded(zz, 24, 6)), 540, 760)
    _cache.pop(('rk', name, int(t * FPS)))
    return cv

def s5(t, d):
    if t < 2.0:
        fr = seq('game', 'walk', t * FPS)
        cv = view(fr, lerp(800, 850, t / 2), 360, lerp(405, 370, t / 2))
        sticker(cv, 'ПЕРВОЕ В МОДЕ', 540, 300, 72, t, .1, plate=DARK)
    else:
        if t < 4.5:
            cv = terminal(t, 'menu', None, 1.0 + .02 * (t - 2))
        elif t < 8.25:
            cv = terminal(t, 'menu', 308, 1.0 + .055 * io((t - 4.5) / .7), 330, t)
        else:
            cv = terminal(t, 'menu', 404, 1.055 + .012 * io((t - 10.8) / .8), lerp(330, 404, io((t - 8.25) / .5)), t)
        sticker(cv, 'ТЕРМИНАЛ КОМПАНИИ', 540, 180, 60, t, 2.75, 4.5, plate=YELLOW, color=DARK)
        sticker(cv, 'СЕРВЕР: 4 монеты', 540, 180, 58, t, 4.6, 8.2, plate=BLUE)
        sticker(cv, '+ МОЩНОСТЬ', 540, 1285, 62, t, 6.5, 8.2, color=YELLOW)
        sticker(cv, 'ОБУЧЕНИЕ: 2 монеты', 540, 180, 54, t, 8.35, plate=CORAL)
        sticker(cv, '+1 УРОВЕНЬ МОДЕЛИ', 540, 1285, 56, t, 10.9, color=YELLOW)
    return cv

def s6(t, d):
    if t < .9:
        cv = terminal(t, 'menu', 502, 1.0 + .07 * t, 500, t)
        sticker(cv, 'ВЫПУСК МОДЕЛИ', 540, 180, 58, t, 0, plate=GREEN, color=DARK)
    elif t < 3.3:
        cv = gen('money', t - .9, 2.4, 1.0, 1.12)
        sticker(cv, '+ КЛИЕНТЫ', 540, 300, 84, t, 1.65, rot=-4)
        sticker(cv, '+ ДЕНЬГИ', 540, 450, 96, t, 2.45, plate=GREEN, color=DARK, rot=4)
    elif t < 4.95:
        cv = terminal(t, 'job', 398, 1.0 + .065 * io((t - 3.3) / 1.2), 398, t)
        sticker(cv, 'ДЕНЕГ НЕТ?', 540, 180, 72, t, 3.45, plate=(230, 57, 70))
    else:
        cv = gen('mine', t - 4.95, d - 4.95, 1.02, 1.14)
        sticker(cv, 'НА ПОДРАБОТКУ!', 540, 320, 70, t, 5.3, plate=YELLOW, color=DARK, rot=-3)
    return cv

def s7(t, d):
    full = (512, 512, 1024)
    p1, p2, p3, p4 = (254, 254, 505), (770, 254, 505), (254, 770, 505), (770, 770, 505)
    # (время, cx, cy, ширина окна): 4 кадра комикса с приближениями
    keys = [(0, *full), (1.2, *full), (1.7, *p1), (2.15, 215, 250, 400),
            (2.45, *p2), (3.1, 850, 215, 300), (3.45, 850, 215, 290), (3.9, 650, 360, 330),
            (4.3, *p3), (5.3, 180, 820, 330), (6.1, 270, 800, 300),
            (6.45, *p1), (7.6, 300, 320, 270), (8.3, 310, 330, 260),
            (8.75, *p3), (9.6, 275, 785, 240), (9.95, 430, 790, 220),
            (10.25, *p4), (d, 750, 775, 250)]
    cv = pan('src/comic4.jpg', keys, t, (W, 1040), 300)
    sticker(cv, 'СЛУЧАЙНЫЕ СОБЫТИЯ', 540, 190, 58, t, .1, 2.25, plate=DARK)
    sticker(cv, 'АУКЦИОН ЧИПОВ', 540, 190, 66, t, 2.35, 3.9, plate=YELLOW, color=DARK, rot=-3)
    sticker(cv, 'ПЕРЕМАНИВАНИЕ', 540, 190, 66, t, 4.15, 6.15, plate=(230, 57, 70), rot=3)
    sticker(cv, 'ТЫ ОБУЧИЛ МОДЕЛЬ…', 540, 190, 56, t, 7.2, 8.45, plate=GREEN, color=DARK)
    sticker(cv, 'А ПРОГРАММИСТА УВЕЛИ!', 540, 190, 54, t, 9.0, plate=(230, 57, 70), rot=-3)
    return cv

def s8(t, d):
    if t < 3.6:
        cv = gen('sneak', t, 3.6, 1.0, 1.15)
        sticker(cv, 'КАКУЮ', 540, 260, 90, t, .05)
        sticker(cv, 'ПОДЛЯНКУ?', 540, 410, 110, t, .6, plate=(230, 57, 70), rot=-4)
    elif t < 9.95:
        cv = blurbg(img('src/gen_sneak.jpg'), .4)
        sticker(cv, 'ПИШИ В КОММЕНТАХ', 540, 280, 62, t, 3.8, plate=YELLOW, color=DARK)
        for i, (nick, msg, col, t0) in enumerate((('@твой_ник', 'твоя идея здесь…', BLUE, 4.3),
                                                  ('2 серия', 'лучшая идея попадёт в мод', CORAL, 6.85))):
            if t >= t0:
                card = cached(('cm', i), lambda: comment(nick, msg, col))
                paste(cv, card, lerp(1600, 540, out3((t - t0) / .45)), 610 + i * 300)
        sticker(cv, 'С ТВОИМ НИКОМ!', 540, 1175, 64, t, 8.5, rot=-3)
    else:
        cv = pan('src/academy.jpg', [(9.95, 512, 512, 700), (d, 512, 512, 880)], t, (W, 1000), 300)
        sticker(cv, 'ПОДПИШИСЬ', 540, 170, 96, t, 10.1, plate=(230, 57, 70), rot=-3)
        sticker(cv, 'СЕРИЯ 2 СКОРО', 540, 1210, 62, t, 11.0, plate=YELLOW, color=DARK)
    return cv

def comment(nick, msg, col):
    im = Image.new('RGBA', (940, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 939, 239], 44, fill=(255, 255, 255, 250))
    d.ellipse([36, 60, 156, 180], fill=col + (255,))
    d.text((96, 120), '?' if nick.startswith('@') else '2', font=font(64), fill='white', anchor='mm')
    d.text((190, 62), nick, font=font(46, weight=800), fill=(20, 22, 30, 255))
    d.text((190, 135), msg, font=font(40, weight=500), fill=(70, 74, 90, 255))
    return np.array(im)[..., [2, 1, 0, 3]].copy()

SC = [s1, s2, s3, s4, s5, s6, s7, s8]
# моменты склеек внутри сцен (вспышка/удар)
CUTS = [sorted(S[1:] + [S[0] + 3.4, S[0] + 7.5, S[1] + 5.2, S[3] + 4.45, S[4] + 2.0, S[5] + .9, S[5] + 3.3, S[5] + 4.95, S[7] + 3.6, S[7] + 9.95])][0]

# ---------------- субтитры ----------------
def chunks(words):
    out, cur = [], []
    for w in words:
        if cur and (len(' '.join(x[2] for x in cur + [w])) > 20 or len(cur) == 3):
            out.append(cur); cur = []
        cur.append(w)
        if w[2][-1] in '.!?…:': out.append(cur); cur = []
    return out + ([cur] if cur else [])
CH = [chunks(s) for s in SUBS]

def caption(words, hi):
    f = font(70)
    lines, cur = [], []
    for i, w in enumerate(words):
        if cur and f.getlength(' '.join(words[j][2].upper() for j in cur + [i])) > 920: lines.append(cur); cur = []
        cur.append(i)
    lines.append(cur)
    im = Image.new('RGBA', (1060, 100 * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        x = 530 - f.getlength(' '.join(words[j][2].upper() for j in ln)) / 2
        for j in ln:
            s = words[j][2].upper()
            d.text((x, 20 + 100 * li), s, font=f, fill=(255, 214, 10, 255) if j == hi else (255, 255, 255, 255),
                   stroke_width=10, stroke_fill=(8, 10, 16, 255))
            x += f.getlength(s + ' ')
    return np.array(im)[..., [2, 1, 0, 3]].copy()

def frame(n):
    g = n / FPS
    k = max(i for i in range(8) if S[i] <= g + 1e-6); t = g - S[k]
    cv = SC[k](t, D[k])
    dc = min((g - c for c in CUTS if g >= c), default=9)
    if dc < .22:
        u = 1 - dc / .22
        z = 1 + .09 * u * u
        cv = cv2.warpAffine(cv, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REPLICATE)
        cv = cv2.addWeighted(cv, 1, np.full_like(cv, 255), .35 * u ** 3, 0)
    for c in CH[k]:
        i0 = CH[k].index(c)
        end = CH[k][i0 + 1][0][0] if i0 + 1 < len(CH[k]) else c[-1][1] + .4
        if c[0][0] <= t < end:
            hi = max([j for j, w in enumerate(c) if w[0] <= t] or [0])
            cap = cached(('cap', k, i0, hi), lambda: caption(c, hi))
            paste(cv, cap, 540, 1420, .86 + .14 * back((t - c[0][0]) / .18))
    cv[0:10, :int(W * g / TOTAL)] = (10, 214, 255)
    return cv

# ---------------- звук ----------------
def audio():
    N = int(TOTAL * SR)
    rng = np.random.default_rng(3)
    voice = np.zeros(N, np.float32)
    for i in range(8):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{R}/src/voice/v{i+1}.mp3', '-af',
                                       'highpass=f=70,loudnorm=I=-15:TP=-2:LRA=9', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'])
        v = np.frombuffer(raw, np.float32)[:int(D[i] * SR)].copy()
        fo = int(.08 * SR); v[-fo:] *= np.linspace(1, 0, fo)
        a = int(S[i] * SR); v = v[:N - a]; voice[a:a + len(v)] += v
    mus = np.zeros(N, np.float32)
    def put(buf, sig, at, g=1.0):
        a = int(at * SR)
        if 0 <= a < N: s = sig[:N - a]; buf[a:a + len(s)] += s * g
    tt = lambda d: np.arange(int(d * SR)) / SR
    def note(m, d, dec, sq=False):
        t = tt(d); p = 2 * np.pi * 440 * 2 ** ((m - 69) / 12) * t
        s = np.sin(p) + (.25 * np.sin(3 * p) + .12 * np.sin(5 * p) if sq else .2 * np.sin(2 * p))
        return (s * np.exp(-t * dec) * np.minimum(1, t / .005)).astype(np.float32)
    t = tt(.25); kick = (np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 35)) / SR) * np.exp(-t * 16)).astype(np.float32)
    t = tt(.06); hat = (np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 90)).astype(np.float32)
    t = tt(.18); clap = (np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 28)).astype(np.float32)
    beat = 60 / 100
    roots = [45, 41, 48, 43]; tri = [(0, 3, 7), (0, 4, 7), (0, 4, 7), (0, 4, 7)]
    for b in range(int(TOTAL / beat) + 1):
        bar = (b // 4) % 4; at = b * beat; r = roots[bar]
        put(mus, kick, at, .8 if b % 2 == 0 else .0)
        if b % 2: put(mus, clap, at, .22)
        for h in (0, .5): put(mus, hat, at + h * beat, .12 if h else .07)
        put(mus, note(r - 12, beat * .9, 4), at, .45)
        for e in range(2):
            m = r + 12 + tri[bar][(b * 2 + e) % 3] + (12 if (b * 2 + e) % 8 > 4 else 0)
            put(mus, note(m, .35, 11, True), at + e * beat / 2, .16)
    fade = np.clip((TOTAL - np.arange(N) / SR) / 2.0, 0, 1); mus *= fade
    fx = np.zeros(N, np.float32)
    def whoosh(d=.35):
        n = rng.standard_normal(int(d * SR)).astype(np.float32)
        n = np.convolve(n, np.ones(12) / 12, 'same') - np.convolve(n, np.ones(80) / 80, 'same')
        return (n * np.sin(np.pi * np.linspace(0, 1, len(n))) ** 2).astype(np.float32)
    def pop(f=600):
        t = tt(.12); return (np.sin(2 * np.pi * np.cumsum(f * (1 + np.exp(-t * 50))) / SR) * np.exp(-t * 35)).astype(np.float32)
    for c in CUTS: put(fx, whoosh(), c - .18, .5); put(fx, kick, c, .5)
    for k, ts in enumerate([[0, 2.2, 6.45, 9.5], [.05, 6.8], [2.0, 3.3, 5.6, 7.05], [5.3, 5.45],
                            [4.6, 8.35], [1.65, 2.45, 3.45, 5.3], [.1, 2.35, 4.15, 7.2, 9.0], [.6, 3.8, 4.3, 6.85, 8.5, 10.1]]):
        for j, x in enumerate(ts): put(fx, pop(520 + 90 * (j % 4)), S[k] + x, .35)
    for i in range(10): put(fx, pop(900 + 40 * i), S[3] + 4.45 + .11 * i, .18)
    for m, x in ((76, 0), (80, .08), (83, .16), (88, .24)):
        put(fx, note(m, 1.0, 4), S[3] + 5.75 + x, .22); put(fx, note(m, .8, 5), S[5] + 2.45 + x, .18)
    # приглушение музыки под голосом
    c = np.cumsum(np.abs(voice), dtype=np.float64); w = SR // 6
    env = (c[np.minimum(np.arange(N) + w // 2, N - 1)] - c[np.maximum(np.arange(N) - w // 2, 0)]) / w
    duck = 1 - .6 * np.clip(env * 14, 0, 1)
    mix = voice + mus * duck * .17 + fx * .28
    mix = np.tanh(mix) * .98
    with wave.open(f'{B}/mix.wav', 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())

def render(part, parts):
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', f'{B}/part{part}.mp4'],
                         stdin=subprocess.PIPE)
    for n in range(NF * part // parts, NF * (part + 1) // parts):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close()
    assert p.wait() == 0

if __name__ == '__main__':
    os.makedirs(B, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == 'prep': prep()
    elif cmd == 'stills':
        for i, g in enumerate(sys.argv[2:]):
            cv2.imwrite(f'{B}/st{i:02d}.jpg', cv2.resize(frame(int(float(g) * FPS)), (360, 640)))
    elif cmd == 'part': render(int(sys.argv[2]), 2)
    elif cmd == 'all':
        audio()
        ps = [subprocess.Popen([sys.executable, __file__, 'part', str(i)]) for i in range(2)]
        assert all(x.wait() == 0 for x in ps)
        open(f'{B}/list.txt', 'w').write(''.join(f"file 'part{i}.mp4'\n" for i in range(2)))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-i', f'{B}/list.txt', '-i', f'{B}/mix.wav',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart',
                        '-shortest', f'{R}/reel.mp4'], check=True)
        print('ok', TOTAL)
