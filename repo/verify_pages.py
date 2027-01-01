#!/usr/bin/env python3
"""Verify the deployed canonical GitHub Pages APT source over live HTTPS."""
import hashlib
import sys
import time
import urllib.request

from build import CHANNELS, fields, validate_release_fields


def get(url, attempts=12, delay=10):
    last = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(
                url + ('?verify=%d' % time.time()),
                headers={'User-Agent': 'Sileo/2.5 APT-HTTP/1.3', 'Cache-Control': 'no-cache'},
            )
            with urllib.request.urlopen(request, timeout=20) as response:
                if response.status != 200:
                    raise ValueError('HTTP %d' % response.status)
                data = response.read(50 * 1024 * 1024 + 1)
            if len(data) > 50 * 1024 * 1024:
                raise ValueError('response too large')
            return data
        except Exception as exc:
            last = exc
            if attempt + 1 < attempts:
                time.sleep(delay)
    raise SystemExit('Pages verification failed for ' + url + ': ' + repr(last))


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: verify_pages.py https://owner.github.io/Repo/')
    base = sys.argv[1].rstrip('/') + '/'
    for variant, channel in CHANNELS.items():
        root = base + (channel['path'] + '/' if channel['path'] else '')
        release_text = get(root + 'Release').decode()
        validate_release_fields(release_text, channel['arch'])
        release = fields(release_text)
        for name in ('Packages', 'Packages.gz', 'Packages.bz2'):
            data = get(root + name)
            entry = hashlib.sha256(data).hexdigest() + ' ' + str(len(data)) + ' ' + name
            if entry not in release['SHA256']:
                raise SystemExit('Release SHA256 mismatch for ' + root + name)

        packages = {}
        for stanza in get(root + 'Packages').decode().strip().split('\n\n'):
            if stanza.strip():
                record = fields(stanza)
                packages.setdefault(record.get('Package', ''), []).append(record)
        for expected in ('local.selectblocks', 'local.selectpacman', 'local.selectflappy', 'local.selectchess'):
            if expected not in packages:
                raise SystemExit('Missing ' + expected + ' in ' + root + 'Packages')

        for package_id, records in packages.items():
            for record in records:
                if record.get('Architecture') != channel['arch']:
                    raise SystemExit('Architecture mismatch for ' + package_id)
                if not record.get('Icon', '').startswith(root):
                    raise SystemExit('Non-canonical icon URL for ' + package_id + ': ' + record.get('Icon', ''))
                deb = get(root + record['Filename'])
                if len(deb) != int(record['Size']) or hashlib.sha256(deb).hexdigest() != record['SHA256']:
                    raise SystemExit('DEB bytes mismatch for ' + package_id)
                if not get(record['Icon']).startswith(b'\x89PNG\r\n\x1a\n'):
                    raise SystemExit('Bad package icon PNG for ' + package_id)

        source_icon = release.get('Icon', '')
        if not source_icon.startswith(root) or not get(source_icon).startswith(b'\x89PNG\r\n\x1a\n'):
            raise SystemExit('Bad repository icon for ' + variant)
        print('Pages OK:', variant, channel['arch'], ', '.join(sorted(packages)))
    print('ALL PAGES CHANNELS VERIFIED')


if __name__ == '__main__':
    main()
