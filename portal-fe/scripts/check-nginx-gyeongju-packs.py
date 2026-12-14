#!/usr/bin/env python3
"""Check the narrow binary pack location without requiring a running daemon."""
from pathlib import Path
import re

config = (Path(__file__).resolve().parents[1] / 'nginx.conf').read_text()
start = config.index('    location ~ "^/dioramas/gyeongju/regional/')
# The location contains a nested empty types block and a regex quantifier.
block = config[start:config.index('\n    }', start) + len('\n    }')]
pattern = re.search(r'location ~ "([^"]+)"', block).group(1)
for name in ['base.0123456789abcdef.bin', 'viewer.0123456789abcdef.bin',
             'context--2_4.0123456789abcdef.bin', 'subject-1113700310000.0123456789abcdef.bin']:
    assert re.fullmatch(pattern, '/dioramas/gyeongju/regional/' + name), name
for path in ['/dioramas/gyeongju/gyeongju.html', '/dioramas/gyeongju/regional/base.bin',
             '/dioramas/gyeongju/regional/base.0123456789abcde.bin',
             '/dioramas/gyeongju/regional/base.0123456789abcdef.bin/extra',
             '/elsewhere/regional/base.0123456789abcdef.bin']:
    assert not re.fullmatch(pattern, path), path
for directive in ['types { }', 'default_type application/octet-stream;', 'gzip off;',
                  'add_header Cache-Control "public, max-age=31536000, immutable";',
                  'add_header X-Robots-Tag $host_robots_tag always;', 'try_files $uri =404;']:
    assert directive in block, directive
assert 'Content-Encoding' not in block
print('PASS: hashed regional pack boundary, binary MIME, immutable cache, gzip off, robots inheritance, strict 404')
