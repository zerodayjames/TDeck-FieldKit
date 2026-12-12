"""Small USGS Topo export pilot, not a regional bulk downloader."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen

SERVICE = 'https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer'
HALF = math.pi * 6378137


def fetch(url, **args):
    parts = urlsplit(url)
    if parts.scheme != 'https' or not (parts.hostname or '').endswith('.nationalmap.gov'):
        raise ValueError('Unexpected export host')
    if args:
        url += ('&' if '?' in url else '?') + urlencode(args)
    with urlopen(url, timeout=60) as response:
        data = response.read(32 << 20)
    if len(data) == 32 << 20:
        raise ValueError('Unexpected response size')
    if not args:
        return data
    obj = json.loads(data)
    if 'error' in obj:
        raise ValueError(obj['error'].get('message', 'Export failed'))
    return obj


def export(z, x, y, root):
    from PIL import Image
    step = 2 * HALF / 2**z
    bounds = ((x-1)*step-HALF, HALF-(y+2)*step, (x+2)*step-HALF, HALF-(y-1)*step)
    meta = fetch(SERVICE+'/export', f='json', bbox=','.join(map(str, bounds)),
                 bboxSR=3857, imageSR=3857, size='768,768', format='png', transparent='false')
    for k, expected in zip(('xmin', 'ymin', 'xmax', 'ymax'), bounds):
        if abs(meta['extent'][k]-expected) > step/2560:
            raise ValueError('USGS returned a shifted extent')
    with Image.open(io.BytesIO(fetch(meta['href']))) as image:
        if image.size != (768, 768):
            raise ValueError('Unexpected map dimensions')
        image = image.convert('RGB')
        for row in range(3):
            for col in range(3):
                left, top = col*256, row*256
                tile = image.crop((left, top, left+256, top+256))
                path = Path('tiles', str(z), str(x+col-1), f'{y+row-1}.jpg')
                (root/path).parent.mkdir(parents=True, exist_ok=True)
                with (root/path).open('xb') as file:
                    tile.save(file, 'JPEG', quality=93)
                digest = hashlib.sha256((root/path).read_bytes()).hexdigest()
                with (root/'SHA256SUMS').open('a', encoding='ascii', newline='\n') as log:
                    print(digest, path.as_posix(), sep='  ', file=log)
    print(f'Zoom {z}: 9 tiles written')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('latitude', type=float)
    p.add_argument('longitude', type=float)
    p.add_argument('low', type=int)
    p.add_argument('high', type=int)
    p.add_argument('--download', type=Path, metavar='NEW_FOLDER')
    a = p.parse_args()
    if not (-85 < a.latitude < 85 and -180 < a.longitude < 180 and 3 <= a.low <= a.high <= 16):
        p.error('Check latitude, longitude and zoom range (3–16).')
    jobs = []
    for z in range(a.low, a.high + 1):
        n = 2**z
        x = int((a.longitude + 180) * n / 360)
        y = int((1 - math.asinh(math.tan(math.radians(a.latitude))) / math.pi) * n / 2)
        if not (0 < x < n-1 and 0 < y < n-1):
            p.error('Pilot cannot cross the grid boundary.')
        jobs.append((z, x, y))
    print(f'{9*len(jobs)} tiles, 3 by 3 per zoom. USGS Topo (US coverage only).')
    if a.download:
        a.download.mkdir()
        for job in jobs:
            export(*job, a.download)
            time.sleep(1)
        print('Complete. Copy only the tiles directory.')
    else:
        print('Plan only. Add --download NEW_FOLDER to send coverage to USGS.')


if __name__ == '__main__':
    main()