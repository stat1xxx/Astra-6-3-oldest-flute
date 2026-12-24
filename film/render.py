import sys, subprocess, math, json
import numpy as np, cv2, cairocffi as cairo
W, H, FPS, T = 1080, 1350, 30, 31.0
NF = int(T * FPS)
CY = (0.35, 0.85, 1.0); WHITE = (1, 1, 1); DIM = (0.6, 0.66, 0.74); GRN = (0.35, 1.0, 0.55); GOLD = (1, 0.8, 0.3)
MONO, SANS, HEAD, DISP = 'JetBrains Mono', 'Chakra Petch', 'Oxanium', 'Orbitron'
def ss(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
PHOTO = cv2.imread('flute.jpg')  # full-size source photo, see media/README.md
_g = cv2.cvtColor(PHOTO, cv2.COLOR_BGR2GRAY); _g = cv2.createCLAHE(2.0, (8, 8)).apply(_g)
_g = cv2.LUT(_g, np.clip(255 * (np.arange(256) / 255) ** 1.08, 0, 255).astype(np.uint8))
PHOTO = cv2.cvtColor(_g, cv2.COLOR_GRAY2BGR); PH, PW = PHOTO.shape[:2]
F = json.load(open('../analysis/flute.json')); P = {k: np.array(v) for k, v in F['photo'].items()}; NOTES = F['notes']
CM = F['cm_per_px']
AX, AY, MH = 540, 88 + 450, 900
FL_C = (P['mouth'] + P['end']) / 2; FL_ANG = math.degrees(math.atan2(*(P['end'] - P['mouth'])[::-1]))
FL_LEN = np.linalg.norm(P['end'] - P['mouth'])
CAM0 = (PW / 2, PH / 2, 1080 / PW * 1.02, 0.0)
CAM1 = (FL_C[0], FL_C[1] - 10, 1050 / FL_LEN, FL_ANG)
def cam(t):
    k = ss(2.8, 5.8, t) * (1 - ss(26.0, 28.5, t))
    cx = CAM0[0] + (CAM1[0] - CAM0[0]) * k; cy = CAM0[1] + (CAM1[1] - CAM0[1]) * k
    z = math.exp(math.log(CAM0[2]) + (math.log(CAM1[2]) - math.log(CAM0[2])) * k) * (1 + 0.04 * ss(0, 3, t) + 0.05 * ss(6, 26, t) * (1 - ss(26, 28.5, t)))
    return cx, cy, z, CAM1[3] * k
def cam_matrix(c):
    cx, cy, z, rd = c; a = math.radians(rd); co, si = math.cos(a), math.sin(a)
    return np.array([[z * co, z * si, AX - z * (co * cx + si * cy)], [-z * si, z * co, AY - z * (-si * cx + co * cy)]])
def tos(M, p): return M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2]
_r = np.random.default_rng(3)
GRAIN = [cv2.resize((_r.standard_normal((H // 2, W // 2)) * 6).astype(np.float32), (W, H)) for _ in range(6)]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.5 * np.clip((((_xx - AX) / 720) ** 2 + ((_yy - AY) / 620) ** 2) ** 1.3, 0, 1))[:, :, None]
# timeline
MEAS0, HOLE0, SCALE0, MEL0, V0 = 6.0, 8.6, 11.6, 17.4, 26.6
SCALE_T = [SCALE0 + k * 1.05 for k in range(5)]
MEL = [(0, 2), (1, 1), (2, 2), (1, 1), (0, 3), (2, 1), (3, 2), (2, 1), (1, 2), (0, 1), (2, 3), (3, 1), (2, 1), (1, 1), (0, 4)]
BEAT = 0.42; MELT = []; tt = MEL0
for n, d in MEL: MELT.append((tt, n, d * BEAT)); tt += d * BEAT
MEL_END = tt
def cur_note(t):
    for k, s in enumerate(SCALE_T):
        if s <= t < s + 0.95: return k
    for s, n, d in MELT:
        if s <= t < s + d: return n
    return None
HOLES = ['h1', 'h2', 'h3', 'h4']             # nearest the mouth first
def open_point(k):                            # k: 0 = all closed, 1 = h4 open, ...
    return P['end'] if k == 0 else P[['h4', 'h3', 'h2', 'h1'][k - 1]]

def compose(i):
    t = i / FPS; c = cam(t); M = cam_matrix(c)
    img = cv2.warpAffine(PHOTO, M.astype(np.float32), (W, H), flags=cv2.INTER_AREA if c[2] < 0.6 else cv2.INTER_CUBIC, borderValue=(14, 14, 16)).astype(np.float32)
    dim = 0.55 + 0.45 * (1 - ss(5.5, 7, t)) + 0.45 * ss(26.0, 27, t) * 0
    img = img * VIG * (0.85 + 0.15 * (1 - ss(5.0, 7.0, t))) + GRAIN[i % 6][:, :, None]
    if t > V0: img *= 1 - 0.6 * ss(V0 + 0.6, V0 + 1.6, t)
    frame = np.zeros((H, W, 4), np.uint8); frame[:, :, :3] = np.clip(img, 0, 255).astype(np.uint8); frame[:, :, 3] = 255
    surf = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    def T_(s, x, y, size, col=WHITE, a=1, font=MONO, bold=False, anchor='l', track=0.0):
        cr.select_font_face(font, 0, 1 if bold else 0); cr.set_font_size(size)
        w = sum(cr.text_extents(ch)[4] + track * size for ch in s) if track else cr.text_extents(s)[4]
        xc = x + {'l': 0, 'c': -w / 2, 'r': -w}[anchor]; cr.set_source_rgba(*col, a)
        if track:
            for ch in s: cr.move_to(xc, y); cr.show_text(ch); xc += cr.text_extents(ch)[4] + track * size
        else: cr.move_to(xc, y); cr.show_text(s)
        return w
    def cap(s, a, y=930, size=32):
        if a <= 0: return
        s = s.upper(); size = int(size * 0.92); tr = 0.03
        cr.select_font_face(HEAD, 0, 1); cr.set_font_size(size)
        w = sum(cr.text_extents(ch)[4] + tr * size for ch in s)
        x0_, y0_, bw, bh = W / 2 - w / 2 - 30, y - size - 14, w + 60, size + 34
        cr.new_path(); cr.set_source_rgba(0.02, 0.04, 0.07, 0.78 * a); cr.rectangle(x0_, y0_, bw, bh); cr.fill()
        cr.set_source_rgba(*CY, 0.55 * a); cr.set_line_width(1.2); cr.rectangle(x0_ + .5, y0_ + .5, bw - 1, bh - 1); cr.stroke()
        cr.set_source_rgba(*CY, a); cr.rectangle(x0_, y0_, 5, bh); cr.fill()
        for dx, dy in ((x0_ + bw - 12, y0_ - 5), (x0_ + bw - 26, y0_ - 5)):
            cr.rectangle(dx, dy, 8, 3); cr.fill()
        T_(s, W / 2 + 2, y, size, WHITE, a, font=HEAD, bold=True, anchor='c', track=tr)
    # header / panel
    cr.set_source_rgba(0.02, 0.03, 0.05, 1); cr.rectangle(0, 0, W, 88); cr.fill()
    cr.set_source_rgba(*CY, 0.35); cr.set_line_width(1); cr.move_to(0, 87.5); cr.line_to(W, 87.5); cr.stroke()
    T_('ASTRA 6.3', 34, 57, 30, CY, font=DISP, bold=True, track=0.06)
    sec = 'SCANNING' if t < MEAS0 else 'MEASURING' if t < SCALE0 else 'TUNING' if t < MEL0 else 'PLAYING' if t < V0 else 'RESULT'
    T_(sec, 262, 54, 19, DIM, font=SANS, bold=True, track=0.12)
    T_('HOHLE FELS · ~40,000 YRS', W - 34, 54, 15, DIM, font=SANS, bold=True, anchor='r', track=0.1)
    cr.set_source_rgba(0.03, 0.05, 0.08, 1); cr.rectangle(0, 988, W, H - 988); cr.fill()
    cr.set_source_rgba(*CY, 0.3); cr.move_to(0, 988.5); cr.line_to(W, 988.5); cr.stroke()
    cap('The oldest musical instrument ever found.', ss(0.3, 0.8, t) * (1 - ss(3.0, 3.4, t)), y=1110, size=30)
    T_('VULTURE BONE  ·  HOHLE FELS CAVE, GERMANY', W / 2, 1175, 19, CY, ss(0.8, 1.2, t) * (1 - ss(3.0, 3.4, t)), font=SANS, anchor='c')
    cap('Nobody has heard it in 40,000 years.', ss(3.4, 3.8, t) * (1 - ss(5.6, 6.0, t)), y=1110, size=30)
    ov = ss(MEAS0, MEAS0 + 0.5, t) * (1 - ss(26.0, 26.8, t))
    m0 = np.array(tos(M, P['mouth'])); m1 = np.array(tos(M, P['end']))
    ax_ = (m1 - m0) / np.linalg.norm(m1 - m0); nrm = np.array([ax_[1], -ax_[0]])
    if ov > 0:
        # ruler under the bone
        r0, r1 = m0 + nrm * -48, m1 + nrm * -48
        k = ss(MEAS0, MEAS0 + 1.4, t); rr = r0 + (r1 - r0) * k
        cr.set_source_rgba(*CY, ov); cr.set_line_width(2); cr.move_to(*r0); cr.line_to(*rr); cr.stroke()
        for j in range(23):
            q = j / 21.8
            if q > k: break
            p = r0 + (r1 - r0) * q; L = 12 if j % 5 == 0 else 6
            cr.move_to(*p); cr.line_to(*(p + nrm * L)); cr.stroke()
        if k > 0.95:
            mid = (r0 + r1) / 2 - nrm * 26
            T_('21.8 cm', mid[0], mid[1] + 8, 24, CY, ov, bold=True, anchor='c')
        T_("MOUTH", max(20, m0[0] - 10), m0[1] - 30, 14, GOLD, ov * ss(MEAS0 + 0.4, MEAS0 + 0.8, t), font=SANS, bold=True, track=0.1)
        # holes
        for j, h in enumerate(HOLES):
            ha = ov * ss(HOLE0 + j * 0.35, HOLE0 + 0.3 + j * 0.35, t)
            if ha <= 0: continue
            hp = np.array(tos(M, P[h])); d = (np.dot(P[h] - P['mouth'], (P['end'] - P['mouth']) / FL_LEN)) * CM
            cr.set_source_rgba(*CY, ha); cr.set_line_width(2.2)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                px, py = hp[0] + sx * 22, hp[1] + sy * 16
                cr.move_to(px, py - sy * 8); cr.line_to(px, py); cr.line_to(px - sx * 8, py); cr.stroke()
            T_(f'{d:.1f} cm', hp[0], hp[1] - 30, 18, CY, ha, bold=True, anchor='c')
        if HOLE0 < t < SCALE0:
            cap('Astra finds the finger holes and measures each one.', ss(HOLE0, HOLE0 + 0.4, t) * (1 - ss(SCALE0 - 0.4, SCALE0, t)), y=930, size=26)
        # air column for the current fingering
        n = cur_note(t)
        if n is not None and t >= SCALE0:
            op = np.array(tos(M, open_point(n))); a_ = ov
            L = np.linalg.norm(op - m0); u = (op - m0) / L
            pts = []
            for q in np.linspace(0, 1, 60):
                amp = 7 * math.sin(math.pi * q) * math.sin(t * 40)
                p = m0 + u * L * q + np.array([u[1], -u[0]]) * amp
                pts.append(p)
            cr.set_source_rgba(0.3, 0.8, 1, 0.25 * a_); cr.set_line_width(14); cr.move_to(*m0); cr.line_to(*op); cr.stroke()
            cr.set_source_rgba(*GOLD, a_); cr.set_line_width(2.5)
            for j, p in enumerate(pts): (cr.move_to if j == 0 else cr.line_to)(*p)
            cr.stroke()
            g_ = cairo.RadialGradient(op[0], op[1], 0, op[0], op[1], 40); g_.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.6 * a_); g_.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
            cr.new_path(); cr.set_source(g_); cr.arc(op[0], op[1], 40, 0, 6.3); cr.fill()
    # bottom panel: fingering chart + readout
    pa = ss(SCALE0 - 0.3, SCALE0 + 0.2, t) * (1 - ss(V0, V0 + 0.5, t))
    if pa > 0:
        T_('FINGERING', 60, 1030, 15, DIM, pa, font=SANS, bold=True, track=0.12)
        T_('PITCH (CALCULATED)', W - 60, 1030, 15, DIM, pa, font=SANS, bold=True, anchor='r', track=0.12)
        n = cur_note(t)
        for k in range(5):
            y = 1066 + k * 52; on = n == k; heard = (t >= SCALE_T[k])
            if not heard: continue
            col = GOLD if on else WHITE; a = pa * (1 if on else 0.55)
            for j in range(4):                          # holes h1..h4, filled = closed
                closed = j < 4 - k
                cx_ = 80 + j * 40
                cr.new_path(); cr.set_source_rgba(*col, a); cr.set_line_width(2); cr.arc(cx_, y - 7, 12, 0, 6.3)
                cr.fill() if closed else cr.stroke()
            name, f, cents = NOTES[k][3], NOTES[k][2], NOTES[k][4]
            if '#' in name:
                xw = T_('B', 300, y, 30, col, a, font=HEAD, bold=True)
                xw += T_('♭', 300 + xw + 1, y, 28, col, a, font=MONO, bold=True) + 1
                T_(name[-1], 300 + xw + 1, y, 30, col, a, font=HEAD, bold=True)
            else: T_(name, 300, y, 30, col, a, font=HEAD, bold=True)
            T_(f'{f:,.0f} Hz', 450, y, 22, col, a)
            T_(f'{cents:+d}¢', 620, y, 18, DIM, a)
            if on:
                cr.set_source_rgba(*GOLD, pa); cr.set_line_width(2)
                for j2, x in enumerate(np.linspace(700, 1020, 120)):
                    yy = y - 8 + 14 * math.sin((x - 700) / 320 * 2 * math.pi * (2 + k) - t * 18)
                    (cr.move_to if j2 == 0 else cr.line_to)(x, yy)
                cr.stroke()
    if SCALE0 <= t < MEL0:
        cap('Each fingering = a different length of air = a note.', ss(SCALE0, SCALE0 + 0.4, t) * (1 - ss(MEL0 - 0.5, MEL0 - 0.1, t)), y=930, size=26)
    if MEL0 <= t < V0:
        cap('Then Astra plays it.', ss(MEL0, MEL0 + 0.3, t) * (1 - ss(MEL0 + 2.0, MEL0 + 2.4, t)), y=930, size=30)
    # verdict
    if t >= V0 + 0.6:
        va = ss(V0 + 0.8, V0 + 1.4, t)
        T_('THE HOLES LAND ON', W / 2, 360, 38, WHITE, va, font=HEAD, bold=True, anchor='c', track=0.05)
        for gw, ga in ((10, 0.10), (5, 0.18)):
            cr.select_font_face(DISP, 0, 1); cr.set_font_size(100); ww = cr.text_extents('G MINOR')[4]
            cr.move_to(W / 2 - ww / 2, 470); cr.text_path('G MINOR'); cr.set_source_rgba(*GOLD, ga * va); cr.set_line_width(gw); cr.set_line_join(1); cr.stroke()
        cr.new_path(); T_('G MINOR', W / 2, 470, 100, GOLD, va, font=DISP, bold=True, anchor='c')
        T_('G  ·  B♭  ·  D  ·  G', W / 2, 545, 34, CY, ss(V0 + 1.3, V0 + 1.8, t), bold=True, anchor='c')
        T_('40,000 YEARS AGO, SOMEONE TUNED A BONE.', W / 2, 670, 30, WHITE, ss(V0 + 1.9, V0 + 2.5, t), font=HEAD, bold=True, anchor='c')
        T_('Pitches calculated from hole spacing (±50 cents). Real sound depends on how it was blown.', W / 2, 1280, 14, DIM, ss(V0 + 2.2, V0 + 2.8, t), anchor='c')
        T_('Photo: Tomatenpflanze, CC BY-SA 4.0 · urmu Blaubeuren', W / 2, 1305, 14, DIM, ss(V0 + 2.2, V0 + 2.8, t), anchor='c')
    surf.flush()
    return frame[:, :, :3].copy()

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for v in sys.argv[2:]: cv2.imwrite(f'st_{v}.jpg', compose(int(float(v) * FPS)))
        print('MEL_END', MEL_END)
    else:
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, NF)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(compose(i).tobytes())
        p.stdin.close(); p.wait()
