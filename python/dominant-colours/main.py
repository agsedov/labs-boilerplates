import cv2
import numpy as np

# 1. Восстановите код в блоках TODO
# 2. Разберитесь, что делает эта программа.
# 3. Подберите такие изображения, которые будут демонстрировать её работу в подходящем случае и в неподходящем.

IMAGE_PATH = 'image.jpg'          # изображение, лежащее рядом с файлом (поместите какое-нибудь)

img_bgr = cv2.imread(IMAGE_PATH)
assert img_bgr is not None, f"Could not open {IMAGE_PATH}"
img = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)     # (h, w, 3) uint8
h, w = img.shape[:2]

# ------------------------------------------------------------------
# Поиск двух основных цветов на изображении с использованием специального алгоритма (кластеризация)
# ------------------------------------------------------------------
_pixels_np = img.reshape(-1, 3).astype(np.float32)
_criteria  = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
_, _, _centers = cv2.kmeans(_pixels_np, 2, None, _criteria, 10,
                            cv2.KMEANS_PP_CENTERS)
dominant = _centers.tolist()                       # [[r,g,b], [r,g,b]]
print("Two dominant colours (RGB):", dominant)

pixels = img.reshape(-1, 3).tolist()
N      = len(pixels)

basis = [
    [float(dominant[0][0]), float(dominant[0][1]), float(dominant[0][2])],
    [float(dominant[1][0]), float(dominant[1][1]), float(dominant[1][2])],
    [0.0, 0.0, 0.0],
]

def cross(a, b): # Эта функция возвращает векторное произведение: важно, что получится вектор, перпендикулярный двум данным
    return [a[1]*b[2] - a[2]*b[1],
            a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0]]

def det3(m):
    return m[0][0] # TODO: реализовать вычисление определителя 3x3. Сейчас возвращается верхний левый элемент

def minor2(m, i, j):
    rows = [r for k, r in enumerate(m) if k != i]
    return ([rows[0][c] for c in range(3) if c != j],
            [rows[1][c] for c in range(3) if c != j])

def cofactor(m, i, j):
    r0, r1 = minor2(m, i, j)
    return ((-1) ** (i + j)) * (r0[0]*r1[1] - r0[1]*r1[0])

def inverse3(m):
    inv = [[0.0]*3 for _ in range(3)] # TODO: реализовать вычисление обратной матрицы. Сейчас возвращается нулевая.

    return inv

def matvec(m, v): #Умножение матрицы на вектор
    return [m[i][0]*v[0] + m[i][1]*v[1] + m[i][2]*v[2] for i in range(3)]

basis[2] = cross(basis[0], basis[1])

# Разложение матрицы по базису
A    = [[basis[j][i] for j in range(3)] for i in range(3)]
Ainv = inverse3(A)

coeffs = []
for p in pixels:
    coeffs.append(matvec(Ainv, [float(p[0]), float(p[1]), float(p[2])]))

# Удаление третьей координаты
for i in range(N):
    coeffs[i][2] = 0.0

# Восстановление
recon_pixels = []
sq_err       = 0.0
b0, b1, b2   = basis
for i in range(N):
    c1, c2, _ = coeffs[i]
    pr = [c1*b0[k] + c2*b1[k] for k in range(3)]     # c3 == 0
    recon_pixels.append(pr)
    p  = pixels[i]
    for k in range(3):
        d = pr[k] - p[k]
        sq_err += d * d

def as_color(rgb):
    return tuple(int(round(v)) for v in rgb)

display = img.copy()
display[h-10:h, w-10:w]    = as_color(dominant[0])
display[h-10:h, w-20:w-10] = as_color(dominant[1])

recon_np = np.array(recon_pixels, dtype=np.float64).reshape(h, w, 3)
recon_np = np.clip(recon_np, 0, 255).astype(np.uint8)

cv2.imshow('original + dominant colours',
           cv2.cvtColor(display,    cv2.COLOR_RGB2BGR))
cv2.imshow('reconstruction (c3 = 0)',
           cv2.cvtColor(recon_np,   cv2.COLOR_RGB2BGR))
cv2.waitKey(0)
cv2.destroyAllWindows()
