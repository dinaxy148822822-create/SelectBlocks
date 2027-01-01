"""Additional pinned packages for the sayadev APT source.

Each package is published from its own GitHub release, pinned by tag and
SHA-256 here so that updating it always requires a deliberate code change.
"""
import bz2
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import urllib.request


PINNED_PACKAGES = [
    {
        'repository': 'dinaxy148822822-create/SelectPacman',
        'tag': 'v1.1.0',
        'version': '1.1.0',
        'package': 'local.selectpacman',
        'name': 'SelectPacman',
        'icon': 'selectpacman-icon.png',
        'variants': {
            'rootless': {
                'file': 'SelectPacman_1.1.0_rootless.deb',
                'sha256': '5f017c5707e859eeafd14c905c81279a13ea859dad5bc4248ce148407a46cb48',
                'architecture': 'iphoneos-arm64',
                'requires': ('firmware (>= 15.0)',),
            },
            'rootful': {
                'file': 'SelectPacman_1.1.0_rootful.deb',
                'sha256': 'd992b56c9dbb07a2f0876322d4ff541bddc3c56183fd7fb44b7cdb34d6686836',
                'architecture': 'iphoneos-arm',
                'requires': ('firmware (>= 14.0)',),
            },
            'rootful-legacy': {
                'file': 'SelectPacman_1.1.0_rootful-legacy.deb',
                'sha256': '4bd46e42e97a7b0f013c4a711e04d357c28e117f279b538504da09c60af4b692',
                'architecture': 'iphoneos-arm',
                'requires': ('firmware (>= 12.0)', 'firmware (<< 14.0)'),
            },
        },
    },
    {
        'repository': 'dinaxy148822822-create/SelectFlappy',
        'tag': 'v1.0.3',
        'version': '1.0.3',
        'package': 'local.selectflappy',
        'name': 'SelectFlappy',
        'icon': 'selectflappy-icon.png',
        'variants': {
            'rootless': {
                'file': 'SelectFlappy_1.0.3_rootless.deb',
                'sha256': 'd5183e71cf51eaffa78a6090fd8591629003a256552140e4593e5befbeff5fff',
                'architecture': 'iphoneos-arm64',
                'requires': ('firmware (>= 15.0)',),
            },
            'rootful': {
                'file': 'SelectFlappy_1.0.3_rootful.deb',
                'sha256': '86980456bca2fa1a89dc4c71d1f3e07d257315053d8cb5b7334d873f3360d734',
                'architecture': 'iphoneos-arm',
                'requires': ('firmware (>= 14.0)',),
            },
            'rootful-legacy': {
                'file': 'SelectFlappy_1.0.3_rootful-legacy.deb',
                'sha256': '87e001980bb8c8e2c3cc46a6ed501f199c72e056808ee4ce3a036abd6991fb88',
                'architecture': 'iphoneos-arm',
                'requires': ('firmware (>= 12.0)', 'firmware (<< 14.0)'),
            },
        },
    },
    {
        'repository': 'dinaxy148822822-create/SelectChess',
        'tag': 'v1.0.1',
        'version': '1.0.1',
        'package': 'local.selectchess',
        'name': 'SelectChess',
        'icon': 'selectchess-icon.png',
        'variants': {
            'rootless': {
                'file': 'SelectChess_1.0.1_rootless.deb',
                'sha256': '14e270357a2afeefce71180dde686e0c44e0b795bc0854a4726a275ef5fae4eb',
                'architecture': 'iphoneos-arm64',
                'requires': ('firmware (>= 15.0)',),
            },
            'rootful': {
                'file': 'SelectChess_1.0.1_rootful.deb',
                'sha256': '5877aa2327e1b3d43804271b98109acc8c26b955f82fe9397143f583547907e7',
                'architecture': 'iphoneos-arm',
                'requires': ('firmware (>= 14.0)',),
            },
            'rootful-legacy': {
                'file': 'SelectChess_1.0.1_rootful-legacy.deb',
                'sha256': 'f3d4a3298d017143f2d3e0e135bdaccf17f44bbf379a9a65ad4040cb3269384b',
                'architecture': 'iphoneos-arm',
                'requires': ('firmware (>= 12.0)', 'firmware (<< 14.0)'),
            },
        },
    },
]


def append_record(folder, record):
    """Preserve existing stanzas and source branding; refresh every index checksum."""
    folder = Path(folder)
    current = (folder / 'Packages').read_bytes()
    existing = [part for part in current.decode().split('\n\n') if part.strip()]
    if any(('Package: ' + record['Package']) in part.splitlines() for part in existing):
        raise ValueError('Duplicate package ID')
    data = current.rstrip(b'\n') + b'\n\n' + ('\n'.join(k + ': ' + v for k, v in record.items()) + '\n\n').encode()
    (folder / 'Packages').write_bytes(data)
    (folder / 'Packages.gz').write_bytes(gzip.compress(data, mtime=0))
    (folder / 'Packages.bz2').write_bytes(bz2.compress(data))
    release = (folder / 'Release').read_text().split('MD5Sum:\n', 1)[0].rstrip('\n')
    release += '\n'
    for label, algorithm in [('MD5Sum', 'md5'), ('SHA256', 'sha256'), ('SHA512', 'sha512')]:
        release += label + ':\n'
        for name in ('Packages', 'Packages.gz', 'Packages.bz2'):
            content = (folder / name).read_bytes()
            release += ' ' + hashlib.new(algorithm, content).hexdigest() + ' ' + str(len(content)) + ' ' + name + '\n'
    (folder / 'Release').write_text(release)


def validate_pinned_metadata(meta, variant, pinned, role='Pinned package'):
    """Reject anything that is not the pinned build for this channel."""
    spec = pinned['variants'][variant]
    if meta.get('Package') != pinned['package']:
        raise ValueError('Unexpected ' + pinned['name'] + ' package identifier')
    if meta.get('Name') != pinned['name']:
        raise ValueError('Unexpected ' + pinned['name'] + ' package name')
    if meta.get('Version') != pinned['version']:
        raise ValueError('Unexpected ' + pinned['name'] + ' package version')
    if meta.get('Architecture') != spec['architecture']:
        raise ValueError(pinned['name'] + ' architecture does not match its channel')
    depends = meta.get('Depends', '')
    if any(requirement not in depends for requirement in spec['requires']):
        raise ValueError(pinned['name'] + ' firmware requirements missing')
    if 'mobilesubstrate' not in depends:
        raise ValueError(pinned['name'] + ' MobileSubstrate dependency missing')


def package_icon_bytes(pinned):
    icon = Path(__file__).with_name(pinned['icon']).read_bytes()
    if not icon.startswith(b'\x89PNG\r\n\x1a\n') or len(icon) > 1024 * 1024:
        raise ValueError(pinned['name'] + ' icon is not a safe PNG')
    return icon


def download(url, limit):
    """Fetch public release bytes without any token, enforcing a hard size cap."""
    request = urllib.request.Request(url, headers={'User-Agent': 'sayadev-apt-builder'})
    with urllib.request.urlopen(request, timeout=60) as response:
        if response.status != 200:
            raise ValueError('Unexpected HTTP status for ' + url)
        length = response.headers.get('Content-Length')
        if length is not None and int(length) > limit:
            raise ValueError('Pinned asset exceeds size limit: ' + url)
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Pinned asset exceeds size limit: ' + url)
    return data


def publish_pinned(out, base_url, entries, workdir):
    # User-requested packages. Updating any pinned package requires a deliberate code change.
    # Only public HTTPS URLs are used: GITHUB_TOKEN in this repository cannot read other repositories.
    out = Path(out)
    workdir = Path(workdir)
    from build import CHANNELS, fields, validate_release_fields
    extra = []
    for pinned in PINNED_PACKAGES:
        repository = pinned['repository']
        tag = pinned['tag']
        release_url = 'https://github.com/' + repository + '/releases/tag/' + tag
        icon = package_icon_bytes(pinned)
        icon_name = pinned['name'].lower() + '-icon-' + hashlib.sha256(icon).hexdigest()[:12] + '.png'
        for variant, spec in pinned['variants'].items():
            name = spec['file']
            url = 'https://github.com/' + repository + '/releases/download/' + tag + '/' + name
            data = download(url, 50 * 1024 * 1024)
            digest = hashlib.sha256(data).hexdigest()
            if digest != spec['sha256']:
                raise ValueError('Pinned ' + pinned['name'] + ' bytes do not match the approved release: ' + variant)
            deb = workdir / name
            deb.write_bytes(data)
            meta = fields(subprocess.check_output(['dpkg-deb', '--field', str(deb)], text=True))
            validate_pinned_metadata(meta, variant, pinned)
            subprocess.run(['dpkg-deb', '--contents', str(deb)], check=True, stdout=subprocess.DEVNULL)
            channel = CHANNELS[variant]
            folder = out / channel['path'] if channel['path'] else out
            channel_url = next(entry['url'] for entry in entries if entry['variant'] == variant)
            shutil.copyfile(deb, folder / 'pool' / name)
            (folder / icon_name).write_bytes(icon)
            for key in ('Filename', 'Size', 'MD5sum', 'SHA1', 'SHA256', 'SHA512', 'Depiction', 'SileoDepiction', 'Icon'):
                meta.pop(key, None)
            meta.update({
                'Filename': 'pool/' + name,
                'Size': str(len(data)),
                'MD5sum': hashlib.md5(data).hexdigest(),
                'SHA256': digest,
                'SHA512': hashlib.sha512(data).hexdigest(),
                'Icon': channel_url + icon_name,
                'Depiction': release_url,
            })
            append_record(folder, meta)
            validate_release_fields((folder / 'Release').read_text(), channel['arch'])
            source_icon = next(entry['icon'] for entry in entries if entry['variant'] == variant)
            extra.append({
                'package': pinned['package'],
                'name': pinned['name'],
                'repository': 'https://github.com/' + repository,
                'release': release_url,
                'variant': variant,
                'url': channel_url,
                'version': meta['Version'],
                'depends': meta['Depends'],
                'file': channel_url + 'pool/' + name,
                'icon': source_icon,
                'package_icon': channel_url + icon_name,
                'description': meta.get('Description', ''),
            })
    return extra
