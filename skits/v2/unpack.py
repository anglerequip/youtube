"""Unpack a v2 cloud render (skits/renders/<name>/3d.mp4 + frames.txt) back into numbered PNG frames.
  python3 unpack.py <render_dir> <frames_dir>"""
import os, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
nums = [int(x) for x in open(os.path.join(src, 'frames.txt')).read().split()]
tmp = os.path.join(dst, '_seq'); os.makedirs(tmp, exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(src, '3d.mp4'), '-start_number', '0', os.path.join(tmp, '%05d.png')], check=True)
got = sorted(os.listdir(tmp))
assert len(got) == len(nums), (len(got), len(nums))
for g, n in zip(got, nums):
    os.replace(os.path.join(tmp, g), os.path.join(dst, f'f{n:04d}.png'))
os.rmdir(tmp)
print('unpacked', len(nums), 'frames')
