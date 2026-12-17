"""Check staged source paths, Python syntax, build manifests and local links."""
import ast
from pathlib import Path
import re
import subprocess

from rebuild import ROOT, TARGETS, inputs


def main():
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT)
    tracked = {Path(name) for name in names.decode().split('\0') if name}
    excluded = {rel for target in TARGETS for rel in inputs(target)}
    errors = []
    for path in sorted(tracked):
        f = ROOT / path
        if path in excluded or f.is_symlink() or not f.is_file():
            errors.append(f'Unexpected path {path}')
            continue
        if path.name not in {'.gitignore', 'Makefile'} and path.suffix not in {
            '.md', '.txt', '.sha256', '.py', '.s', '.i', '.c', '.h', '.sh'
        }:
            errors.append(f'Check file type {path}')
        data = f.read_text(encoding='utf-8')
        if '\0' in data:
            errors.append(f'Binary content in {path}')
        if path.suffix == '.py':
            ast.parse(data, filename=str(path))
        if path.suffix == '.md':
            for link in re.findall(r'\]\(([^)]+)\)', data):
                if link.startswith(('https://', 'http://', '#')):
                    continue
                if not (f.parent / link.split('#')[0]).exists():
                    errors.append(f'{path} has a missing link to {link}')
    for name in excluded:
        if subprocess.run(['git', 'check-ignore', '-q', '--', str(name)], cwd=ROOT).returncode != 0:
            errors.append(f'Private input needs a Git ignore rule for {name}')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Checked {len(tracked)} source and documentation files and {len(excluded)} external paths.')


if __name__ == '__main__':
    main()
