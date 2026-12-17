"""Assemble a local copy using separately prepared private inputs and vasm."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
VK1 = 'virtualkarting'
VK2 = 'virtualkarting2'
TARGETS = ('vk1-aga', 'vk1-rtg', 'vk2-aga', 'vk2-rtg')


def inputs(target):
    names = (ROOT / 'inputs' / (target + '.txt')).read_text().splitlines()
    for name in names:
        path = Path(name)
        if path.is_absolute() or '..' in path.parts or path.parts[0] not in (VK1, VK2):
            raise ValueError(name)
        yield path


def assemble(target, work, vasm, dest):
    project, mode = target.split('-')
    if project == 'vk1':
        cwd = work / VK1
        src = 'work/track-stream/prototype'
        entry = f'{src}/vk_live_{mode}.s'
        includes = [src, 'prototype/include', 'vendor/kalms-c2p']
        flags = ['FRESH_RACE', 'STARTUP_FLYOVER', 'NATIVE_SESSION',
                 'PERF_PROFILE', 'SCENE_PROFILE', 'GROUND_FAST', 'MEMORY_PROFILE',
                 'PERSIST_SETTINGS', 'NATIVE_PRESENTATION']
        flags += ['AGA_DIRECT_LOW', 'AGA_FIXED_C2P'] if mode == 'aga' else ['RTG_VARIABLE']
    else:
        cwd = work / VK2
        entry = f'native/{mode.upper()}.s'
        includes = ['native', '../virtualkarting/prototype/include',
                    '../virtualkarting/prototype', '../virtualkarting/vendor/kalms-c2p']
        flags = ['STARTUP_FLYOVER']
        if mode == 'aga':
            flags += ['AGA_DIRECT_LOW', 'VK2_SKY_PAIR', 'VK2_LOW_BFEXT']
    args = [vasm, '-quiet', '-m68030', *['-D' + f + '=1' for f in flags],
            '-Fhunkexe', '-kick1hunks', *['-I' + p for p in includes],
            '-o', str(dest), entry]
    subprocess.run(args, check=True, cwd=cwd)
    print(hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private', type=Path, help='parent of the prepared project trees')
    parser.add_argument('--target', choices=TARGETS, action='append', help='repeat for multiple targets')
    parser.add_argument('--vasm', default='vasmm68k_mot')
    parser.add_argument('--out', type=Path, default=ROOT / 'out')
    parser.add_argument('--check', action='store_true', help='list missing inputs and exit')
    args = parser.parse_args()
    targets = args.target or TARGETS
    needed = sorted({p for t in targets for p in inputs(t)})
    missing = [str(p) for p in needed if not (args.private / p).is_file()]
    if missing:
        raise SystemExit(f'Missing {len(missing)} prepared files\n' + '\n'.join(missing))
    if args.check:
        print(f'{len(needed)} prepared inputs found')
        return
    compiler = shutil.which(args.vasm)
    if not compiler:
        parser.error('set --vasm to the Motorola-syntax vasm executable')
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        # Only stage source trees used by the assembler. No bulk copy of a private project.
        for path in ('virtualkarting/prototype', 'virtualkarting/work/track-stream',
                     'virtualkarting2/native', 'virtualkarting2/aga_display.s'):
            source = ROOT / path
            if source.is_dir():
                shutil.copytree(source, work / path)
            else:
                shutil.copyfile(source, work / path)
        for rel in needed:
            dst = work / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(args.private / rel, dst)
        for target in targets:
            assemble(target, work, str(Path(compiler).resolve()), out / target.upper())


if __name__ == '__main__':
    main()
