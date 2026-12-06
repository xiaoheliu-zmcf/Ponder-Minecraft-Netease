# -*- coding: utf-8 -*-
#作者: 追梦次方-Studio

"""
[版权声明]
本项目的所有版权归追梦次方-Studio所有
[警告]
如果你能看到该脚本的明文,且不属于团队成员,说明你通过反编译手段或通过其他手段获取了该项目的脚本源代码,版权归追梦次方-Studio所有,请立即删除.
请不要洗稿或二次打包并发布,该行为侵犯了我方的著作权属于违法行为
"""

import mod.client.extraClientApi as clientApi

ClientSystem = clientApi.GetClientSystemCls()
from ..modCommon import modConfig
from .uiScripts.uiProxy import HoverProxy, _PROXIES_BY_SCREEN

KEY_W = '87'


class CreatePonderClientSystem(ClientSystem):

    def __init__(self, namespace, systemName):
        ClientSystem.__init__(self, namespace, systemName)
        self._proxy = HoverProxy()
        self._wIsDown = False
        self._pendingOpen = None
        self._uiRegistered = False
        self._initTicks = 0
        ns = clientApi.GetEngineNamespace()
        name = clientApi.GetEngineSystemName()
        self.ListenForEvent(ns, name, 'UiInitFinished', self, self.OnUiInitFinished)
        self.ListenForEvent(ns, name, 'PushScreenEvent', self, self.OnPushScreen)
        self.ListenForEvent(ns, name, 'PopScreenEvent', self, self.OnPopScreen)
        self.ListenForEvent(ns, name, 'OnKeyPressInGame', self, self.OnKeyPressInGame)
        self.ListenForEvent(ns, name, 'OnScriptTickClient', self, self.OnTickClient)

    def Destroy(self):
        pass

    def OnUiInitFinished(self, args=None):
        ok = clientApi.RegisterUI(
            modConfig.ModName, modConfig.PonderUIName,
            modConfig.PonderUIPath, modConfig.PonderUIDef)
        self._uiRegistered = bool(ok)
        print('[思索] UI 注册: %s' % ok)

    def OnPushScreen(self, args=None):
        if not args:
            return
        screenDef = args.get('screenDef', None)
        if screenDef and screenDef != modConfig.PonderUIDef:
            self._proxy.bind(screenDef)

    def OnPopScreen(self, args=None):
        if not args:
            return
        screenDef = args.get('screenDef', None)
        if screenDef:
            self._proxy.unbind(screenDef)
        if not _PROXIES_BY_SCREEN:
            self._wIsDown = False

    def OnKeyPressInGame(self, args=None):
        if not args or str(args.get('key', '')) != KEY_W:
            return
        if str(args.get('isDown', '0')) == '0':
            self._wIsDown = False
            self._proxy.cancelHold()
            return
        if args.get('screenName', '') == 'hud_screen':
            self._wIsDown = False
            return
        self._wIsDown = True

    def OnTickClient(self, args=None):
        if not self._uiRegistered:
            self._initTicks += 1
            if self._initTicks >= 20:
                ok = clientApi.RegisterUI(
                    modConfig.ModName, modConfig.PonderUIName,
                    modConfig.PonderUIPath, modConfig.PonderUIDef)
                self._uiRegistered = bool(ok)
                print('[思索] UI 兜底注册: %s' % ok)
        if self._pendingOpen is not None:
            itemId = self._pendingOpen
            self._pendingOpen = None
            node = clientApi.PushScreen(
                modConfig.ModName, modConfig.PonderUIName,
                {'itemId': itemId, 'sceneIndex': 0})
            print('[思索] PushScreen %s -> %s (%s)' % (
                itemId, bool(node),
                type(node).__name__ if node else 'None'))
            return

        itemId = self._proxy.getHoveredItemId() if self._wIsDown else ''
        if not itemId:
            if self._wIsDown:
                self._proxy.cancelHold()
            return
        if not self._proxy.stepHold(itemId, self._wIsDown):
            return
        self._proxy.cancelHold()
        self._wIsDown = False
        clientApi.PopTopUI()
        self._pendingOpen = itemId
