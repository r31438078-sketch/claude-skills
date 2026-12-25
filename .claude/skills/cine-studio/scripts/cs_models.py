"""Model files for Cine Studio: where they come from, their licences, and a checked download.

Every model is fetched once into ~/.cache/cine-studio/models (override with CINE_STUDIO_CACHE), pinned to a
repository commit and checked against its SHA-256 before use. All run on the CPU with ONNX Runtime.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

CACHE = os.environ.get('CINE_STUDIO_CACHE', os.path.expanduser('~/.cache/cine-studio'))
MODELS_DIR = os.path.join(CACHE, 'models')

HF = 'https://huggingface.co'
MODELS = {
    # Relative depth (inverse depth) from one photo. Small is Apache-2.0; the larger Depth Anything V2 sizes are
    # CC BY-NC 4.0, so they are not used here.
    'depth': dict(file='depth_anything_v2_small.onnx', size=99060839,
                  sha256='afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c',
                  url=f'{HF}/onnx-community/depth-anything-v2-small/resolve/4472b7362082ad9968fee890ca0f1e5aca36b93d/onnx/model.onnx',
                  licence='Apache-2.0', source='Depth Anything V2 Small, ONNX export by onnx-community',
                  also=['~/.cache/freevid/models/depth-anything-v2-small.onnx']),
    # Subject cut-out (dichotomous image segmentation, IS-Net general use), 1024x1024 input. About 1 GB of memory and
    # 3 s on 4 CPU cores; BiRefNet-lite was tried and needed 7 GB.
    'matte': dict(file='isnet-general-use.onnx', size=178648008,
                  sha256='60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a',
                  url='https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx',
                  licence='Apache-2.0', source='IS-Net (Qin et al., DIS), weights as released with rembg'),
    # Filling what the camera sees behind the subject and past the photo's edges. 512x512 input.
    'inpaint': dict(file='lama_fp32.onnx', size=208044816,
                    sha256='1faef5301d78db7dda502fe59966957ec4b79dd64e16f03ed96913c7a4eb68d6',
                    url=f'{HF}/Carve/LaMa-ONNX/resolve/c3c0c9e468934d62e79c329e35d82dd09ff8c444/lama_fp32.onnx',
                    licence='Apache-2.0', source='LaMa big-lama (Suvorov et al. 2022), ONNX port by Carve'),
    # Faces and their eyes, nose and mouth, for moves that aim at a face.
    'face': dict(file='yunet_2023mar.onnx', size=232589,
                 sha256='8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4',
                 url=f'{HF}/opencv/face_detection_yunet/resolve/3cc26e7f1014a5ee5d74a42acee58bafc9d0a310/face_detection_yunet_2023mar.onnx',
                 licence='MIT', source='YuNet face detector (Shiqi Yu), OpenCV Zoo'),
}


def _sha256(path, chunk=1 << 22):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''):
            h.update(b)
    return h.hexdigest()


def _ok(path, spec):
    return os.path.isfile(path) and os.path.getsize(path) == spec['size'] and _sha256(path) == spec['sha256']


def path(name, quiet=False):
    """Absolute path of a checked model file, downloading it first if needed."""
    spec = MODELS[name]
    os.makedirs(MODELS_DIR, exist_ok=True)
    dest = os.path.join(MODELS_DIR, spec['file'])
    if os.path.isfile(dest) and os.path.getsize(dest) == spec['size']:
        return dest  # size checked on every use; the full hash was checked when it arrived
    for alt in spec.get('also', []):  # reuse an identical copy another tool already downloaded
        alt = os.path.expanduser(alt)
        if _ok(alt, spec):
            try:
                os.symlink(alt, dest)
            except OSError:
                shutil.copyfile(alt, dest)
            return dest
    if not quiet:
        print(f'cine-studio: downloading {name} model ({spec["size"] / 1e6:.0f} MB, {spec["licence"]})', file=sys.stderr)
    fd, tmp = tempfile.mkstemp(dir=MODELS_DIR, suffix='.part')
    os.close(fd)
    try:
        subprocess.run(['curl', '-sS', '-L', '--fail', '--retry', '3', '-m', '1800', '-o', tmp, spec['url']], check=True)
        if not _ok(tmp, spec):
            raise RuntimeError(f'{name} model failed its checksum; not used')
        os.replace(tmp, dest)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return dest


_SESSIONS = {}


def session(name):
    """A cached ONNX Runtime CPU session for one model."""
    if name not in _SESSIONS:
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = max(1, (os.cpu_count() or 4))
        so.log_severity_level = 3
        _SESSIONS[name] = ort.InferenceSession(path(name), so, providers=['CPUExecutionProvider'])
    return _SESSIONS[name]


def status():
    rows = []
    for k, s in MODELS.items():
        p = os.path.join(MODELS_DIR, s['file'])
        have = os.path.isfile(p) and os.path.getsize(p) == s['size']
        rows.append((k, 'ready' if have else 'not downloaded', f"{s['size'] / 1e6:.0f} MB", s['licence'], s['source']))
    return rows
