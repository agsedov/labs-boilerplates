import os, random
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ---------------- I/O ----------------
def load_csv(path):
    xs, ys = [], []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = [p.strip() for p in line.split(',')]
            try:
                x, y = float(parts[0]), float(parts[1])
            except ValueError:
                continue
            xs.append(x); ys.append(y)
    return xs, ys

def make_sample(path, n=80, k_true=2.0, b_true=3.0, noise=1.2, seed=0):
    random.seed(seed)
    with open(path, 'w') as f:
        f.write('x,y\n')
        for _ in range(n):
            x = random.uniform(-5, 5)
            y = k_true * x + b_true + random.gauss(0, noise)
            f.write(f'{x:.4f},{y:.4f}\n')

# ---------------- Сумма расстояний от всех точек до прямой y=kx+b ----------------
def total_distance(k, b, xs, ys):
    s = 0.0
    n = len(xs)
    for i in range(n):
        x = xs[i]
        y = ys[i]
        s += 0 # TODO: Прибавить к сумме расстояние от точки (x,y) до прямой y=kx+b  (kx-y+b=0)
    return s

# ---------------- fit (records trajectory) ----------------
def fit_trajectory(xs, ys, k=1.0, b=1.0, eps=1e-5, tol=1e-9, max_iter=50000):
    """Run the gradient-descent loop and return [(iter, k, b, D), ...]."""
    move = 0.1
    d0 = total_distance(k, b, xs, ys)
    frames = [(0, k, b, d0)]

    for it in range(1, max_iter + 1):
        dk = (total_distance(k + eps, b, xs, ys) - d0) / eps
        db = (total_distance(k, b + eps, xs, ys) - d0) / eps
        g = (dk * dk + db * db) ** 0.5
        if g < 1e-14:
            print(f'  stop: gradient ~ 0 at iter {it}')
            break

        k_new = k - move * dk / g
        b_new = b - move * db / g
        d1 = total_distance(k_new, b_new, xs, ys)

        if d1 < d0 - tol:                       # significant gain
            k, b, d0 = k_new, b_new, d1
            frames.append((it, k, b, d0))
        else:                                    # no gain -> shrink step
            move *= 0.5
            if move < 1e-12:
                print(f'  stop: step too small at iter {it}')
                break

    return frames, k, b

# ---------------- main ----------------
def main():
    path = 'data.csv'
    if not os.path.exists(path):
        make_sample(path)
    xs, ys = load_csv(path)
    print(f'loaded {len(xs)} points from {path}')

    frames, k_fin, b_fin = fit_trajectory(xs, ys)
    D_fin = total_distance(k_fin, b_fin, xs, ys)
    print(f'\nfitted:  y = {k_fin:.4f} x + {b_fin:.4f}')
    print(f'total distance D(k,b) = {D_fin:.4f}')
    print(f'total iterations: {len(frames) - 1}')

    # --- subsample so the animation stays snappy ---
    max_frames = 300
    if len(frames) > max_frames:
        stride = len(frames) // max_frames
        vis = frames[::stride]
        if vis[-1] != frames[-1]:
            vis.append(frames[-1])
    else:
        vis = frames

    # --- figure ---
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    pad = 0.1 * (ymax - ymin + 1e-9)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(xs, ys, s=18, color='tab:blue', label='data')
    line, = ax.plot([], [], color='tab:red', lw=2, label='y = kx + b')
    info = ax.text(0.02, 0.98, '', transform=ax.transAxes,
                   va='top', ha='left', fontsize=10, family='monospace',
                   bbox=dict(boxstyle='round', fc='white', alpha=0.85))
    ax.set_xlim(xmin - 0.3, xmax + 0.3)
    ax.set_ylim(ymin - pad, ymax + pad)
    ax.set_xlabel('x'); ax.set_ylabel('y')
    ax.grid(alpha=0.3); ax.legend(loc='lower right')
    ax.set_title('Gradient descent on Σ point-to-line distances')

    def update(i):
        it, k, b, D = vis[i]
        line.set_data([xmin, xmax], [k * xmin + b, k * xmax + b])
        info.set_text(f'iter  {it:6d}\nk = {k:7.4f}\nb = {b:7.4f}\nD = {D:8.4f}')
        return line, info

    ani = FuncAnimation(fig, update, frames=len(vis),
                        interval=25, blit=False, repeat=False)
    fig._ani = ani                 # keep a reference alive
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    main()
