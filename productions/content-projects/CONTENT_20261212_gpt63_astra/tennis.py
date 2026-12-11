"""Analytic 3D flight. Event times from the OpenAI figure, coordinates illustrative."""

from design import *
import ctypes

native = ctypes.CDLL(str(O / "_private/felt.so"))
native.felt.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_float]
native.felt.restype = None


def ball(f, x, y, r, phase):
    size = 660 if r > 225 else 444 if r > 85 else 116
    data = np.zeros((size, size, 4), np.uint8)
    native.felt(data.ctypes.data, size, float(phase))
    f.glow(x, y, r * 1.55, LIME, 0.24)
    f.blit(pic(data), x - r, y - r, r * 2, r * 2)


def orbit(f, x, y, r, t):
    f.glow(x + r * 0.24, y, r * 2.1, "#30A5E3", 0.43)
    for i in range(4):
        f.c.save()
        f.c.translate(x, y)
        f.c.rotate(-24 + 1.8 * i)
        a = 1.58 + i * 0.19
        f.c.drawOval(rect(-a * r, -r * 0.6, 2 * a * r, 1.2 * r), paint(ICE, 0.33 - i * 0.045, 1.8))
        theta = pi * (i * 0.7 - 0.18 * t)
        f.dot(a * r * sin(theta), r * 0.6 * cos(theta), 4, ICE, 0.9)
        f.c.restore()
    rnd = random.Random(77)
    for i in range(180):
        b, bw = rnd.uniform(-2.6, 0.2), rnd.gauss(0.16, 0.21)
        u = b + (t * 0.50 % 3)
        u = (u + 0.22) % 3.2 - 2.7
        xx = x + r * u
        yy = y + r * (bw - 0.49 * u)
        f.seg(
            xx,
            yy,
            xx + r * rnd.uniform(0.001, 0.10),
            yy - r * 0.02,
            LIME if i % 3 == 1 else ICE,
            1 + rnd.random() * 3,
            rnd.random() * 0.74,
        )
    ball(f, x, y, r, 0.69 + t * 0.64)


def flight(t):
    # Initial server at the baseline, first contact on the court then the return.
    if t <= 0.68:
        a = t / 0.68
        q = a + 0.125 * a * (1 - a)
        return (1.75 - 4.24 * q, -11.7 + 17.46 * q, 0.045 + 3.10 * (1 - a) + 4.905 * t * (0.68 - t))
    d = t - 0.68
    a = d / 0.72
    q = a + 0.09 * a * (1 - a)
    return (-2.49 - 2.02 * q, 5.76 + 8.36 * q, 0.045 + 1.04 * a + 4.905 * d * (0.72 - d))


def stage(f, cx, cy, w, h, az, el, q, *, path=True, showall=False, bright=0.98, radius=17, marks=True):
    ca, sa, ce, se = cos(az), sin(az), cos(el), sin(el)

    def iso(x, y, z):
        d = y * ca + x * sa
        s = 44 / (44 + d * ce - z * se)
        return (x * ca - y * sa) * s, (-d * se - z * ce) * s

    corners = [iso(x, y, 0) for x in (-5.6, 5.6) for y in (-12.1, 14.2)] + [
        iso(*flight(0)),
        iso(*flight(1.4)),
    ]
    xs, ys = zip(*corners)
    sc = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    dx = cx - sc * (min(xs) + max(xs)) / 2
    dy = cy - sc * (min(ys) + max(ys)) / 2

    def P(x, y, z=0):
        u, v = iso(x, y, z)
        return dx + u * sc, dy + v * sc

    def line(a, b, c=ICE, width=2.7, alpha=0.87):
        f.seg(*P(*a), *P(*b), c, width, alpha * bright)

    for x in range(-26, 27, 2):
        line((x, -24), (x, 24), ICE, 1, 0.089)
    for y in range(-24, 25, 2):
        line((-26, y), (26, y), ICE, 1, 0.089)
    corners = [(-5.48, -11.885), (-5.48, 11.885), (5.48, 11.885), (5.48, -11.885)]
    for z, c, alpha in [(-0.55, "#123251", 0.9), (-0.23, "#145074", 0.9), (0, "#14658C", 0.95)]:
        f.path([P(*t, z) for t in corners], c, 0, alpha * bright, True)
    f.path(
        [P(x, y) for x, y in [(-4.115, -11.885), (-4.115, 11.885), (4.115, 11.885), (4.115, -11.885)]],
        "#15477A",
        0,
        0.88 * bright,
        True,
    )
    for n in range(4):
        line(corners[n], corners[(n + 1) % 4], ICE, 3.3)
    for s in [1, -1]:
        line((s * 4.115, -11.885), (s * 4.115, 11.885))
        line((-4.115, s * 6.4), (4.115, s * 6.4))
        line((0, 11.885 * s), (0, 11.53 * s))
    line((0, -6.4), (0, 6.4))
    f.path([P(-5.7, 0), P(5.7, 0), P(5.7, 0, 1.10), P(-5.7, 0, 1.10)], BLACK, 0, 0.58, True)
    for i in range(49):
        a = (i - 24) * 5.7 / 24
        line((a, 0), (a, 0, 0.92 + 0.18 * (a / 5.7) ** 2), ICE, 1.2, 0.38)
    for i in range(5):
        line((-5.7, 0, i * 0.18), (5.7, 0, i * 0.18), ICE, 1.2, 0.35)
    for x in [-5.7, 5.7]:
        line((x, 0), (x, 0, 1.11), WHITE, 5)
    f.path([P(i * 0.57, 0, 0.92 + 0.18 * (i / 10) ** 2) for i in range(-10, 11)], WHITE, 4, bright)
    if not path:
        return

    def stroke(to, c, b, a):
        pts = [P(*flight(float(t))) for t in np.linspace(0, to, 78)]
        f.path(pts, c, b, a)

    stroke(1.4, WHITE, 2, 0.28)
    for t in np.linspace(0, 1.4, 24):
        x, y, z = flight(t)
        f.dot(*P(x, y), 2.2, BLACK, 0.62)
    if showall:
        stroke(1.4, LIME, 5, 0.76)
    stroke(q, LIME, 17, 0.13)
    stroke(q, LIME, 7, 0.9)
    for j, t in enumerate([0, 0.68, 1.4]):
        x, y, z = flight(t)
        if q < t - 0.002 and not showall:
            continue
        u, v = P(x, y, z)
        if j != 1:
            line((x, y, 0), (x, y, z), ICE, 2, 0.5)
        f.dot(u, v, 9 if j == 1 else 6, CORAL if j == 1 else WHITE)
        if marks:
            f.dot(u, v, 24 if j == 1 else 14, CORAL if j == 1 else WHITE, 0.8, 3)
            if q >= t:
                dt = cl((q - t) / 0.38)
                f.dot(u, v, 24 + 70 * dt, LIME, 1 - dt, 3)
    x, y, z = flight(q)
    xx, yy = P(x, y)
    u, v = P(x, y, z)
    f.dot(xx, yy, radius * 0.88, INK, 0.76)
    f.glow(u, v, radius * 3.8, LIME, 0.54)
    f.dot(u, v, radius, LIME)
    f.dot(u - radius * 0.29, v - radius * 0.29, radius * 0.43, WHITE, 0.88)
    return P
