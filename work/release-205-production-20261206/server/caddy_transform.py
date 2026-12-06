"""Strict in-memory transform. Never return/log operator network operands."""
import re


def block(text, opening):
    start=text.index(opening);brace=text.index('{',start);depth=1;at=brace+1
    while depth:
        if at>=len(text):raise ValueError('unbalanced_block')
        if text[at]=='{':depth+=1
        if text[at]=='}':depth-=1
        at+=1
    return text[start:at]


def transform(text):
    if '@gameModeCountV3Excluded' in text:raise ValueError('already_transformed')
    site=block(text,'\nwz2100.uk {')
    excluded=block(site,'\t@gameModeCountExcluded {')
    lines=[line.strip() for line in excluded.splitlines()[1:-1] if line.strip()]
    if len(lines)!=2 or lines[0]!='method POST' or not lines[1].startswith('remote_ip '):
        raise ValueError('unexpected_operator_exclusion')
    cloned=excluded.replace('@gameModeCountExcluded','@gameModeCountV3Excluded',1)
    cloned=cloned[:-1]+'\theader X-WZ-Telemetry-Schema 3\n\t}'
    route=block(site,'\troute @gameModeCount {')
    if route.count('respond @gameModeCountExcluded 204')!=1:raise ValueError('missing_legacy_exclusion')
    proxy=block(route,'\t\treverse_proxy 127.0.0.1:8796 {')
    staging_proxy=proxy.replace('reverse_proxy 127.0.0.1:8796','reverse_proxy @gameModeCountV3Excluded 127.0.0.1:8797',1)
    updated_route=route.replace('\n', '\n'+staging_proxy+'\n',1)
    updated_site=site.replace(excluded,excluded+'\n'+cloned,1).replace(route,updated_route,1)
    if updated_site.count('respond @gameModeCountExcluded 204')!=1:raise ValueError('legacy_exclusion_changed')
    return text.replace(site,updated_site,1)
