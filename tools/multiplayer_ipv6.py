"""Retained SOCKFS adaptations for the Android raw-TCP (IPv4 + IPv6) bridge."""
from pathlib import Path
import os

PATCHES = (
    ('createSocket(family,type,protocol){if(family!=2){throw new FS.ErrnoError(5)}',
     'createSocket(family,type,protocol){if(family!=2&&family!=10){throw new FS.ErrnoError(5)}'),
    ('url=url+parts[0]+":"+port+"/"+parts.slice(1).join("/")',
     'var tcpHost=parts[0];if(tcpHost.includes(":")&&!tcpHost.startsWith("["))tcpHost="["+tcpHost+"]";url=url+tcpHost+":"+port+"/"+parts.slice(1).join("/")'),
)

def patch_loader(source):
    # Stock web SOCKFS rejects IPv6 because its WebSocket backend cannot use it.
    # This application's adapter instead opens a real Android TCP socket. Its
    # existing sockaddr/DNS functions already handle AF_INET6 (10).
    for old, new in PATCHES:
        if source.count(new)==1 and old not in source:
            continue
        if source.count(old)!=1 or new in source:
            raise RuntimeError('Multiplayer socket runtime changed; review IPv6 adaptation')
        source=source.replace(old,new,1)
    return source

def ensure_android_ipv6(root):
    path=Path(root)/'app/src/main/assets/multiplayer/warzone2100.js'
    before=path.read_bytes();after=patch_loader(before.decode('utf-8')).encode('utf-8')
    if before!=after:
        temporary=path.with_name(path.name+'.ipv6-new')
        temporary.write_bytes(after)
        os.replace(temporary,path) # Frozen/hardlinked originals remain intact.

if __name__=='__main__':
    ensure_android_ipv6(Path(__file__).resolve().parents[1])
