import zipfile, re, sys, html
from xml.etree import ElementTree as ET
def paras(path):
    z = zipfile.ZipFile(path)
    secs = sorted([n for n in z.namelist() if re.match(r'Contents/section\d+\.xml', n)], key=lambda x: int(re.findall(r'\d+', x)[0]))
    out = []
    for s in secs:
        root = ET.fromstring(z.read(s))
        for p in root.iter():
            if p.tag.endswith('}p'):
                # only direct text runs (skip nested tables' paragraphs duplicates by checking parent later)
                t = ''.join((x.text or '') for x in p.iter() if x.tag.endswith('}t'))
                out.append(t)
    return out
if __name__ == '__main__':
    P = paras(sys.argv[1])
    open(sys.argv[2], 'w').write('\n'.join(P))
    print(len(P))
