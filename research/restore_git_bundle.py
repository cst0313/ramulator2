#!/usr/bin/env python3
"""Restore the portable snapshot offline, preserving its shallow baseline."""
import argparse
from pathlib import Path
import subprocess

BASE = 'c6c7a5de0cef35935d6fad7369e6271406798865'
BRANCH = 'research/pgx-ddr5-hbm-public'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    bundle = args.bundle.resolve(strict=True)
    destination = args.destination.expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=False)
    def git(*parts):
        subprocess.run(['git', *parts], cwd=destination, check=True)
    git('init', '--initial-branch=' + BRANCH)
    # Git bundles omit shallow metadata. Declare the actual boundary before
    # fetching, without rewriting the original baseline or descendant commits.
    (destination / '.git' / 'shallow').write_text(BASE + '\n', encoding='ascii')
    git('fetch', str(bundle), BRANCH)
    git('reset', '--hard', 'FETCH_HEAD')  # fresh destination only
    git('fsck', '--full')
    git('remote', 'add', 'github', 'https://github.com/cst0313/ramulator2.git')
    git('log', '-3', '--oneline')
    print('Restored. No network access or GitHub push was performed.')

if __name__ == '__main__':
    main()
