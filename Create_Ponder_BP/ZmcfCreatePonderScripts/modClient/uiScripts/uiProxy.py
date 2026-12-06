# -*- coding: utf-8 -*-
#作者: 追梦次方-Studio

"""
[版权声明]
本项目的所有版权归追梦次方-Studio所有
[警告]
如果你能看到该脚本的明文,且不属于团队成员,说明你通过反编译手段或通过其他手段获取了该项目的脚本源代码,版权归追梦次方-Studio所有,请立即删除.
请不要洗稿或二次打包并发布,该行为侵犯了我方的著作权属于违法行为
"""

import time

try:
    import gui
except Exception:
    gui = None

import mod.client.extraClientApi as clientApi

levelId = clientApi.GetLevelId()
compFactory = clientApi.GetEngineCompFactory()

_PROXIES_BY_SCREEN = {}
_INPUT_MODE_KEYBOARD = 0


def _isKeyboardMode():
    try:
        mode = compFactory.CreatePlayerView(levelId).GetToggleOption(
            clientApi.GetMinecraftEnum().OptionId.INPUT_MODE)
        return mode == _INPUT_MODE_KEYBOARD
    except Exception:
        return True


def _getStackCount(screenName, slotPath):
    try:
        text = str(gui.get_text(
            screenName, slotPath + '/item_cell/item/stack_count_label')).strip()
    except Exception:
        return 1
    return int(text) if text.isdigit() else 1


def _getItemUiData(screenName, slotPath):
    data = {}
    if gui is not None:
        try:
            data = gui.get_ui_item(
                screenName,
                slotPath + '/item_cell/item/common.item_renderer') or {}
        except Exception:
            data = {}
    if 'auxValue' not in data and 'auxVaule' in data:
        data['auxValue'] = data.get('auxVaule')
    data.setdefault('itemName', 'minecraft:air')
    data.setdefault('auxValue', 0)
    return data


class HoverProxy(object):

    HOLD_DECAY = 0.05
    HOVER_TIP_TEXT = '\n\n§8按住 [§7W§8] 开始思索'
    PROGRESS_BAR_LEN = 20

    def __init__(self):
        self.screenName = None
        self.itemData = {}
        self._holdValue = 0.0
        self._holdPrev = 0.0
        self._holdStepAt = 0.0
        self._holdItemId = ''

    def bind(self, screenName):
        if not screenName or gui is None:
            return
        self.screenName = screenName
        _PROXIES_BY_SCREEN[screenName] = self
        try:
            gui.add_button_handler(
                screenName, 'button.container_slot_hovered', self,
                self.onHover, 1)
            gui.add_button_handler(
                screenName, 'button.container_take_all_place_all', self,
                self.onHover, 1)
            gui.bind_string_handler(
                screenName, '#hover_text_suffix', self, self.hoverText)
            gui.bind_string_handler(
                screenName, '#tooltip_text_suffix', self, self.hoverText)
        except Exception:
            pass

    def unbind(self, screenName):
        if gui is None:
            return
        if _PROXIES_BY_SCREEN.get(screenName) is self:
            _PROXIES_BY_SCREEN.pop(screenName, None)
        try:
            gui.remove_button_handler(screenName, 'button.container_slot_hovered')
            gui.remove_button_handler(screenName, 'button.container_take_all_place_all')
            gui.unbind_handler(screenName, '#hover_text_suffix')
            gui.unbind_handler(screenName, '#tooltip_text_suffix')
        except Exception:
            pass
        self.cancelHold()
        if self.screenName == screenName:
            self.screenName = None
            self.itemData = {}

    def onHover(self, args=None):
        if not self.screenName or not args or gui is None:
            return
        buttonPath = args.get('ButtonPath', '')
        if '/' not in buttonPath:
            return
        slotPath = buttonPath[buttonPath.find('/'):buttonPath.rfind('/')]
        try:
            text = gui.get_text(
                self.screenName,
                slotPath + '/item_button_ref/hover/highlight/hover_text/patch_mapping')
        except Exception:
            text = ''
        data = {'count': _getStackCount(self.screenName, slotPath), 'text': text}
        data.update(_getItemUiData(self.screenName, slotPath))
        self.itemData = data

    def getHoveredItemId(self):
        from ...modCommon import PonderScenes
        name = self.itemData.get('itemName', '')
        if not name:
            return ''
        return name if PonderScenes.Has(name) else ''

    def stepHold(self, itemId, held):
        self._holdPrev = self._holdValue
        self._holdStepAt = time.time()
        if held and itemId:
            if itemId != self._holdItemId:
                self._holdItemId = itemId
                self._holdValue = self._holdPrev = 0.0
            if self._holdValue >= 1.0:
                return True
            v = self._holdValue
            self._holdValue = min(1.0, v + max(0.25, v) * 0.25)
            return False
        self._holdValue = max(0.0, self._holdValue - self.HOLD_DECAY)
        if self._holdValue <= 0.0:
            self._holdItemId = ''
        return False

    def cancelHold(self):
        self._holdValue = self._holdPrev = 0.0
        self._holdItemId = ''

    def _renderBar(self):
        frac = time.time() - self._holdStepAt - 0.05
        frac = 0.0 if frac < 0.0 else 1.0 if frac > 1.0 else frac
        v = self._holdPrev + (self._holdValue - self._holdPrev) * frac
        progress = min(1.0, max(0.0, v * 8.0 - 7.0))
        filled = int(self.PROGRESS_BAR_LEN * progress)
        return ('§7§l' + '|' * filled +
                '§8§l' + '|' * (self.PROGRESS_BAR_LEN - filled))

    def hoverText(self):
        itemId = self.getHoveredItemId()
        if not itemId or not _isKeyboardMode():
            return ''
        if self._holdItemId == itemId and self._holdValue > 0.0:
            return '\n\n' + self._renderBar()
        return self.HOVER_TIP_TEXT
