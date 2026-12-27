#!/usr/bin/env python3
"""Writes gfx/pictures.json from map.json. Change the tables here, not there."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ITEMS = {i['id']: i for i in json.load(open(os.path.join(HERE, 'map.json')))}
FIRST, OFFSET, LENGTH = 0x61A8, 5987, 40535

pictures, data = [], []


def check(address, length, id_):
    """The map and the region must agree about where the bytes are."""
    for item in ITEMS.values():
        a = int(item.get('address', '0'), 16)
        for p in item['pieces']:
            if a <= address < a + p['length'] and p['offset'] + address - a == OFFSET + address - FIRST:
                return
    sys.exit('%s: 0x%04X is not in the map' % (id_, address))


def picture(id_, address, width, height, count=1, palette='common', **more):
    check(address, width * height * count, id_)
    p = {'id': id_, 'region': 'game', 'address': '0x%04X' % address, 'kind': 'font' if count > 1 else 'bitmap',
         'width_bytes': width, 'height': height, 'sets': [palette]}
    if count > 1:
        p['count'] = count
    pictures.append(dict(p, **more))


def item(name, id_, count=None):
    i = ITEMS[id_]
    data.append({'id': name, 'region': 'game', 'address': i['address'], 'length': i['pieces'][0]['length']})


# Tiles of the rooms, one picture for each set. A set has the tiles that its
# blocks use.
for name, count in (('a', 125), ('b', 116), ('c', 122), ('d', 77), ('e', 88), ('f', 19), ('g', 40)):
    picture('tiles/' + name, FIRST + 8 * ITEMS['tiles/rooms']['sets'][name], 1, 8, count)
picture('tiles/pole', 0xEF19, 1, 8)
picture('tiles/font', 0x7630, 1, 8, 93)
picture('tiles/logo', 0xC3EF, 1, 8, 9)
picture('tiles/marker', 0xED14, 1, 7)
# Again a tile that a cell of a block shows in another way. tools/art/tiles.py
# writes the list.
for number, name, tile in json.load(open(os.path.join(ROOT, 'tools', 'art', 'variants.json'))):
    picture('tiles/x' + number, FIRST + 8 * (ITEMS['tiles/rooms']['sets'][name] + tile), 1, 8)
# The moving things: four frames each, named by the first one. The game shows
# 97, 101 and 105 as rows of 11 to 24.
for frame in [1, 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49, 53, 57, 61, 73, 77]:
    picture('sprites/f%d' % frame, 0x9C40 + 48 * frame, 2, 24, 4, 'sprites')
picture('menu/title', 0x7B70, 32, 64, kind='screen')

for name, id_ in (('exits', 'table/exits'), ('locks', 'table/locks'), ('enemies', 'table/enemies'),
                  ('objects', 'table/objects'), ('object_places', 'objects/all'), ('names', 'table/names'),
                  ('jump', 'rules/jump'), ('panel_pixels', 'panel/pixels'), ('panel_colours', 'panel/colours'),
                  ('text_pockets', 'text/pockets'), ('text_won', 'text/won'), ('text_plant', 'text/plant'),
                  ('text_keys', 'text/keys'), ('text_game', 'text/game'), ('text_full', 'text/full'),
                  ('text_over', 'text/over')):
    item(name, id_)

tables = {
    'regions': [{'name': 'game', 'page': 48, 'first': '0x%04X' % FIRST,
                 'pieces': [{'file': 1, 'offset': OFFSET, 'length': LENGTH}]}],
    'groups': [{'name': 'game', 'region': 'game', 'page': 53, 'pages': 15, 'pictures': ['tiles', 'sprites', 'menu']}],
    'sets': [{'name': 'common', 'first': 0, 'count': 240}, {'name': 'program', 'first': 240, 'count': 16},
             {'name': 'sprites', 'first': 0, 'count': 256}, {'name': 'title', 'first': 0, 'count': 256}],
    'pictures': pictures, 'data': data}
with open(os.path.join(ROOT, 'gfx', 'pictures.json'), 'w') as f:
    f.write('{\n' + ',\n'.join(' "%s": [\n%s\n ]' % (k, ',\n'.join('  ' + json.dumps(x) for x in v))
                              for k, v in tables.items()) + '\n}\n')
