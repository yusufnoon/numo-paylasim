"""Numo müzik kütüphanesi v2: birbirinden belirgin biçimde farklı 8 parça (16 sn, telifsiz, TimGM6mb ile)."""
import tinysoundfont as tsf, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; SF = '/usr/share/sounds/sf2/TimGM6mb.sf2'

def render(programs, notes, secs, tail=3.5, gain=-8):
    s = tsf.Synth(samplerate=SR, gain=gain); sid = s.sfload(SF)
    for ch, (bank, prog) in programs.items(): s.program_select(ch, sid, bank, prog, is_drums=(ch == 9))
    q = []
    for t, ch, k, v, d in notes:
        if t < secs: q.append((t, 1, ch, k, v)); q.append((min(t + d, secs + tail - .05), 0, ch, k, 0))
    q.sort(key=lambda e: (e[0], e[1])); out = []; cur = 0
    for t, on, ch, k, v in q:
        n = int(t * SR) - cur
        if n > 0: out.append(np.frombuffer(s.generate(n), dtype=np.float32)); cur += n
        (s.noteon(ch, k, v) if on else s.noteoff(ch, k))
    tot = int((secs + tail) * SR)
    if tot > cur: out.append(np.frombuffer(s.generate(tot - cur), dtype=np.float32))
    return np.concatenate(out).reshape(-1, 2)

def finish(a, secs, verb=.3, lp=12000, warm=False, seed=0):
    a = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), a, axis=0)
    if warm:
        rng = np.random.default_rng(seed); nz = rng.normal(0, .003, a.shape)
        a = a + sosfilt(butter(2, [900, 6000], 'band', fs=SR, output='sos'), nz, axis=0)
    rng = np.random.default_rng(seed + 7); L = int(2.2 * SR)
    ir = rng.normal(0, 1, (L, 2)) * np.exp(-np.linspace(0, 6.5, L))[:, None]; ir /= np.abs(ir).sum(0) / 6
    wet = np.stack([fftconvolve(a[:, c], ir[:, c])[:len(a)] for c in range(2)], 1)
    a = (1 - verb * .5) * a + verb * wet
    n = int(secs * SR); a = a[:n]
    f = int(.6 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]; a[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
    a = np.tanh(a * 1.4); return a / (np.abs(a).max() + 1e-9) * .89

def save(a, path):
    x = (np.clip(a, -1, 1) * 32767).astype('<i2'); w = wave.open(path, 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()

IV = {'m': [0, 3, 7], 'M': [0, 4, 7], 'm7': [0, 3, 7, 10], 'M7': [0, 4, 7, 11], 'add9': [0, 4, 7, 14], 'madd9': [0, 3, 7, 14], 'sus2': [0, 2, 7], '7': [0, 4, 7, 10], '6': [0, 4, 7, 9]}
def ch(root, kind, base=60): return [base + root + i for i in IV[kind]]
def grid(bpm, secs): beat = 60 / bpm; return beat, int(round(secs / (4 * beat)))
SECS = 16

def kristal():   # gizemli, zarif: celesta arpej + sıcak pad + derin bas, davul yok
    bpm = 84; beat, bars = grid(bpm, SECS); prog = [(2, 'madd9'), (10, 'M7'), (5, 'add9'), (0, 'sus2')]; N = []
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 62)
        for kk in c[:3]: N.append((t0, 1, kk - 12, 40, 4 * beat))
        N.append((t0, 2, 38 + r, 70, 4 * beat))
        seq = c + [c[1] + 12, c[2] + 12, c[0] + 24, c[2] + 12]
        for j in range(8): N.append((t0 + j * .5 * beat, 0, seq[j % len(seq)] + 12, 60 - 4 * (j % 2), .9 * beat))
    return {0: (0, 8), 1: (0, 89), 2: (0, 33)}, N, dict(verb=.45)

def kalp():      # duygusal piyano + yaylılar
    bpm = 70; beat, bars = grid(bpm, SECS); prog = [(0, 'add9'), (7, 'M'), (9, 'm7'), (5, 'M7')]; N = []
    mel = [76, 74, 72, 71, 72, 74, 76, 79]
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 55)
        N.append((t0, 0, 36 + r if r < 8 else 24 + r, 70, 3.8 * beat))
        for j, kk in enumerate([c[0], c[2], c[1] + 12, c[2], c[0] + 12, c[2], c[1] + 12, c[2]]): N.append((t0 + j * .5 * beat, 0, kk, 52, 1.2 * beat))
        for kk in c[:3]: N.append((t0, 1, kk, 34, 4 * beat))
        if b % 2 == 1: N.append((t0, 0, mel[b % 8], 64, 2 * beat)); N.append((t0 + 2 * beat, 0, mel[(b + 3) % 8], 58, 2 * beat))
    return {0: (0, 0), 1: (0, 48)}, N, dict(verb=.4)

def gunes():     # akustik gitar, alkış, hafif ve neşeli
    bpm = 112; beat, bars = grid(bpm, SECS); prog = [(7, 'M'), (2, 'M'), (4, 'm'), (0, 'M')]; N = []
    pat = [0, .75, 1.5, 2, 2.5, 3.25, 3.5]
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 55) + [ch(r, k, 55)[0] + 12]
        for j, p in enumerate(pat):
            for i, kk in enumerate(c): N.append((t0 + p * beat + i * .012, 0, kk, 66 if p in (0, 2) else 50, .5 * beat))
        N.append((t0, 2, 40 + r if r < 5 else 28 + r, 74, 1.5 * beat)); N.append((t0 + 2 * beat, 2, 47 + r if r < 5 else 35 + r, 64, 1.5 * beat))
        for q in range(4):
            N.append((t0 + q * beat, 9, 36, 72 if q in (0, 2) else 0, .1))
            if q in (1, 3): N.append((t0 + q * beat, 9, 39, 70, .1))
            N.append((t0 + (q + .5) * beat, 9, 70, 40, .1))
    return {0: (0, 25), 2: (0, 32), 9: (128, 0)}, N, dict(verb=.2)

def house():     # deep house: düz kick, offbeat hihat, synth bas, rhodes akorları
    bpm = 122; beat, bars = grid(bpm, SECS); prog = [(9, 'm7'), (5, 'M7'), (0, 'M7'), (7, '6')]; N = []
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 57)
        for q in range(4):
            N.append((t0 + q * beat, 9, 36, 96, .1)); N.append((t0 + (q + .5) * beat, 9, 42, 56, .08))
            if q in (1, 3): N.append((t0 + q * beat, 9, 39, 60, .1))
        for p in (.5, 1.75, 2.5, 3.5):
            for kk in c: N.append((t0 + p * beat, 0, kk, 58, .4 * beat))
        bassn = 33 + r if r < 7 else 21 + r
        for p in (0, .75, 1.5, 2.5, 3, 3.75): N.append((t0 + p * beat, 2, bassn + (12 if p == 3.75 else 0), 84, .35 * beat))
    return {0: (0, 4), 2: (0, 38), 9: (128, 0)}, N, dict(verb=.2)

def kutu():      # müzik kutusu + arp: masalsı, tatlı
    bpm = 96; beat, bars = grid(bpm, SECS); prog = [(4, 'M'), (11, 'M'), (1, 'm'), (9, 'M')]; N = []
    mel = [[83, 80, 76, 80], [78, 75, 71, 75], [80, 76, 73, 76], [81, 76, 73, 69]]
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 64 if r < 6 else 52)
        for j, kk in enumerate(mel[b % 4]): N.append((t0 + j * beat, 0, kk, 70, 1.4 * beat)); N.append((t0 + (j + .5) * beat, 0, mel[b % 4][(j + 2) % 4] - 12, 46, beat))
        for j, kk in enumerate(c): N.append((t0 + j * .25 * beat, 1, kk - 12, 50, 3 * beat))
        N.append((t0, 2, 40 + r if r < 8 else 28 + r, 56, 3.8 * beat))
    return {0: (0, 10), 1: (0, 46), 2: (0, 32)}, N, dict(verb=.45)

def kalimba():   # kalimba + marimba + shaker: rahat, güneşli
    bpm = 100; beat, bars = grid(bpm, SECS); prog = [(5, 'M'), (0, 'M'), (2, 'm'), (10, 'M')]; N = []
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 65 if r < 7 else 53)
        seq = [c[0], c[2], c[1] + 12, c[2], c[0] + 12, c[2], c[1], c[2]]
        for j in range(8): N.append((t0 + j * .5 * beat + (.04 if j % 2 else 0), 0, seq[j], 72 - 8 * (j % 2), .6 * beat))
        for p in (0, 1.5, 3): N.append((t0 + p * beat, 1, c[0] - 12, 60, .5 * beat))
        N.append((t0, 2, 41 + r if r < 7 else 29 + r, 70, 1.8 * beat)); N.append((t0 + 2.5 * beat, 2, 41 + r + 7 if r < 7 else 29 + r + 7, 60, 1.2 * beat))
        for q in range(8): N.append((t0 + q * .5 * beat, 9, 82, 36 + 14 * (q % 2), .05))
        N.append((t0, 9, 36, 64, .1)); N.append((t0 + 2.5 * beat, 9, 36, 48, .1)); N.append((t0 + beat, 9, 37, 44, .1)); N.append((t0 + 3 * beat, 9, 37, 44, .1))
    return {0: (0, 108), 1: (0, 12), 2: (0, 33), 9: (128, 0)}, N, dict(verb=.25)

def sinema():    # sinematik: yaylılar + koro + timpani, merak ve gerilim
    bpm = 80; beat, bars = grid(bpm, SECS); prog = [(9, 'm'), (5, 'M'), (0, 'M'), (4, 'M')]; N = []
    for b in range(bars):
        r, k = prog[b % 4]; t0 = b * 4 * beat; c = ch(r, k, 57)
        for kk in c: N.append((t0, 0, kk, 50 + 4 * b, 4 * beat))
        for kk in c[:2]: N.append((t0, 1, kk + 12, 42 + 3 * b, 4 * beat))
        N.append((t0, 2, 33 + r if r < 8 else 21 + r, 80, 3 * beat))
        for p in ((0, 1, 2, 3) if b >= bars // 2 else (0, 2)): N.append((t0 + p * beat, 0 if False else 3, 45 + (r % 5), 70 + 6 * (b >= bars // 2), .5 * beat))
        for j in range(8): N.append((t0 + j * .5 * beat, 4, c[j % 3] + 24, 34 + 3 * b, .45 * beat))
    return {0: (0, 48), 1: (0, 52), 2: (0, 43), 3: (0, 47), 4: (0, 45)}, N, dict(verb=.5)

def hiphop():    # yavaş hip-hop: 808 bas, hihat ritmi, piyano
    bpm = 140; beat, bars = grid(bpm, SECS); prog = [(1, 'm7'), (9, 'M7'), (4, 'M'), (11, 'm')]; N = []
    for b in range(bars):
        r, k = prog[(b // 2) % 4]; t0 = b * 4 * beat; c = ch(r, k, 60)
        if b % 2 == 0:
            for i, kk in enumerate(c): N.append((t0 + i * .03, 0, kk, 58, 7 * beat))
        N.append((t0, 9, 36, 100, .2)); N.append((t0 + 2.5 * beat, 9, 36, 80, .2)); N.append((t0 + 2 * beat, 9, 40, 84, .2))
        for q in range(8): N.append((t0 + q * .5 * beat, 9, 42, 44 + 14 * (q % 2 == 0), .05))
        if b % 2 == 1: [N.append((t0 + 3 * beat + z * .125 * beat, 9, 42, 50, .03)) for z in range(8)]
        bassn = 25 + r if r < 10 else 13 + r
        N.append((t0, 2, bassn, 96, 1.8 * beat)); N.append((t0 + 2.5 * beat, 2, bassn, 80, 1.2 * beat))
    return {0: (0, 0), 2: (0, 38), 9: (128, 0)}, N, dict(verb=.25, warm=True)

TR = {'kristal': kristal, 'kalp': kalp, 'gunes': gunes, 'house': house, 'kutu': kutu, 'kalimba': kalimba, 'sinema': sinema, 'hiphop': hiphop}
if __name__ == '__main__':
    import sys
    for name in (sys.argv[1:] or TR):
        progs, N, fx = TR[name](); a = render(progs, N, SECS); a = finish(a, SECS, seed=hash(name) % 97, **fx); save(a, f'v2-{name}.wav'); print('ok', name)
