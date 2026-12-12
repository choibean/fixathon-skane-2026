"""Render the refractive glass loop used by the Remotion composition."""

from pathlib import Path
import subprocess

import numpy as np


SIZE = 640
FPS = 30
SECONDS = 8
TAU = np.pi * 2
SPACE = np.linspace(-1.12, 1.12, SIZE, dtype=np.float32)
X, Y = np.meshgrid(SPACE, SPACE)


def softbox(x, y, cx, cy, width, height):
    return np.exp(-((x - cx) / width) ** 2 - ((y - cy) / height) ** 2)


def environment(x, y):
    band = softbox(x, y, -.2, -.44, .75, .075)
    window = softbox(x, y, -.57, -.17, .15, .55)
    violet = softbox(x, y, .72, .12, .39, .58)
    mint = softbox(x, y, .2, .65, .71, .31)
    blue = softbox(x, y, -.52, .59, .54, .62)
    soft = softbox(x, y, .06, -.22, .76, .68)
    red = .026 + .58 * band + .63 * window + .51 * violet + .12 * mint + .14 * soft
    green = .043 + .8 * band + .71 * window + .19 * violet + .56 * mint + .24 * blue + .16 * soft
    blue = .062 + .91 * band + .8 * window + .73 * violet + .43 * mint + .52 * blue + .24 * soft
    return np.stack((red, green, blue), axis=-1)


def image_at(frame):
    t = TAU * frame / (FPS * SECONDS)
    tilt = -.21 + .26 * np.sin(t)
    yaw = .17 * np.cos(t)
    u = X * np.cos(tilt) - Y * np.sin(tilt)
    v = (X * np.sin(tilt) + Y * np.cos(tilt)) / (.79 + .10 * np.cos(t))
    angle = np.arctan2(v, u)
    radius = np.hypot(u, v)
    spine = .59 + .076 * np.sin(2 * angle - t) + .048 * np.sin(3 * angle + t)
    thickness = .219 + .061 * np.sin(2 * angle + t + .7) + .025 * np.cos(3 * angle - t)
    rho = (radius - spine) / thickness
    depth = np.sqrt(np.maximum(0, 1 - rho ** 2))
    surface = thickness * depth + (.07 * np.cos(2 * angle + t) + yaw * u) * depth

    dy, dx = np.gradient(surface, SPACE[1] - SPACE[0])
    normal = np.sqrt(1 + dx ** 2 + dy ** 2)
    nx, ny, nz = -dx / normal, -dy / normal, 1 / normal
    fresnel = .045 + .81 * (1 - nz) ** 2.8
    rx, ry = 2 * nx * nz, 2 * ny * nz
    reflected = environment(rx + yaw, ry)

    # Offset each color channel through the thicker portions of the glass.
    tx = X - nx * (.22 + .42 * depth)
    ty = Y - ny * (.22 + .42 * depth)
    dispersion = (1 - nz) * .12
    transmitted = np.stack((
        environment(tx + dispersion, ty)[..., 0],
        environment(tx, ty)[..., 1],
        environment(tx - dispersion, ty)[..., 2],
    ), axis=-1)
    thread = np.exp(-((np.sin(11 * ty + 2.1 * np.sin(4 * tx + t)) + .05) / .16) ** 2)
    thread *= softbox(tx, ty, .16, .08, .73, .7)
    glint_direction = np.maximum(0, -.53 * nx - .62 * ny + .578 * nz)
    glint = glint_direction ** 29 + .23 * np.maximum(0, .66 * nx + .36 * ny + .655 * nz) ** 50
    mask = np.clip((1 - np.abs(rho)) * SIZE / 14 + .5, 0, 1)
    inner_rim = np.exp(-((np.abs(rho) - .984) / .025) ** 2)
    rim_light = (.32 + .3 * np.sin(3 * angle - t)) * inner_rim
    color = transmitted * (1 - fresnel[..., None]) * .72 + reflected * fresnel[..., None] * 1.33
    color += (glint * .57 + rim_light + .18 * thread * depth)[..., None] * np.array([.78, .93, 1])
    color *= mask[..., None]
    spill = .09 * np.exp(-((radius - spine) / (thickness * 1.57)) ** 4)
    color += spill[..., None] * np.array([.23, .62, .68])
    return np.uint8(np.clip(color, 0, 1) ** .86 * 255)


def render():
    output = Path(__file__).parents[1] / "public" / "liquid-glass-loop.mp4"
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-i", "-", "-an", "-c:v",
               "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-movflags", "+faststart", str(output)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for frame in range(FPS * SECONDS):
            encoder.stdin.write(image_at(frame).tobytes())
    if encoder.returncode:
        raise subprocess.CalledProcessError(encoder.returncode, command)


if __name__ == "__main__":
    render()
