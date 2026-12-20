"""Windows / Linux setup for the seamless carousel. Safe to re-run; prints "All set" when everything works.

  python scripts/setup_windows.py [--test]

Builds a private env in ~/.seamless-carousel (nothing else on the computer changes), installs rembg as the
local stand-in for Apple Vision, then builds the shipped demo as a self test. First run downloads about
400 MB (packages and two cut-out models). $0, no accounts.
"""
import os, subprocess, sys, venv
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
HOME = Path(os.environ.get('SEAMLESS_HOME', Path.home() / '.seamless-carousel'))
PY = HOME / 'venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
PKGS = ['numpy', 'opencv-python-headless', 'pillow', 'pillow-heif', 'playwright', 'rembg[cpu]']


def run(*cmd):
    if subprocess.run([str(c) for c in cmd]).returncode:
        sys.exit(f'setup failed at: {" ".join(map(str, cmd[1:]))}')


def main():
    if not PY.exists():
        print('building the private Python env ...')
        venv.create(HOME / 'venv', with_pip=True)
    if subprocess.run([str(PY), '-c', 'import numpy, cv2, PIL, pillow_heif, playwright, rembg'],
                      capture_output=True).returncode:
        print('installing packages ...')
        run(PY, '-m', 'pip', 'install', '-q', *PKGS)
    run(PY, '-m', 'playwright', 'install', 'chromium')
    mark = HOME / 'selftest.ok'
    if '--test' in sys.argv or not mark.exists():
        print('self test: building the demo carousel (downloads the cut-out models the first time) ...')
        run(PY, '-I', '-B', '-X', 'utf8', SCRIPTS / 'selftest.py')
        mark.write_text(str(SCRIPTS))
    print('All set')


if __name__ == '__main__':
    main()
