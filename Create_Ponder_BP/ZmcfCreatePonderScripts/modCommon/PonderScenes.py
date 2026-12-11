# -*- coding: utf-8 -*-
#作者: 追梦次方-Studio

SCENES = {
    'xh_create:creative_motor': {
        'id': 'creative_motor',
        'title': '创造马达',
        'scene': 0,
        'lines': [
            '创造马达是机械动力的起点。',
            '它可以在没有燃料的情况下持续提供转速。',
            '用传动轴把它连接到别的机械上。',
        ],
        'scale': 0.42,
        'rot_x': -30.0,
        'rot_y': -35.0,
        'rot_z': 0.0,
        'rotation_axis': (1, 1, 1),
        'render_depth': -100,
    },
}


def Get(blockName):
    if not blockName:
        return None
    if blockName in SCENES:
        return SCENES[blockName]
    if ':' in blockName:
        parts = blockName.split(':')
        if len(parts) >= 3:
            return SCENES.get('%s:%s' % (parts[0], parts[1]))
    return None


def Has(blockName):
    return Get(blockName) is not None


def AllItemNames():
    return tuple(SCENES.keys())
