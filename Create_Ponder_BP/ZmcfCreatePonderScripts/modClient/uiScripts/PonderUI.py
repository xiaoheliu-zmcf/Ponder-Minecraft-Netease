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

ScreenNode = clientApi.GetScreenNodeCls()
ViewBinder = clientApi.GetViewBinderCls()
from ...modCommon import modConfig, PonderScenes

ROOT = '/panel/black'
DOLL_PATH = ROOT + '/netease_paper_doll'
TITLE_PATH = ROOT + '/icon/title'
ITEM_PATH = ROOT + '/icon/item_renderer'
BTN_CLOSE = ROOT + '/close@common.button'
BTN_PAUSE = ROOT + '/pause@common.button'
BTN_REPLAY = ROOT + '/replay@common.button'
BTN_NEXT = ROOT + '/next_or_last@common.button'
BTN_SLOW = ROOT + '/slow_mode@common.button'
PROGRESS_PATH = ROOT + '/progressb/progress_bar'
SEEK_PATH = ROOT + '/progressb/seek_btn@common.button'
FILL_PATH = PROGRESS_PATH + '/filled_progress_bar@netease_editor_template_namespace.filled_progress_bar'


class PonderUI(ScreenNode):

    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        param = param or {}
        self.itemId = param.get('itemId', None)
        self.scene = PonderScenes.Get(self.itemId)
        self.doll = None
        scene = self.scene or {}
        self._rotX = float(scene.get('rot_x', -30.0))
        self._rotY = float(scene.get('rot_y', -35.0))
        self._rotZ = float(scene.get('rot_z', 0.0))
        self._scale = float(scene.get('scale', 0.42))
        self._axis = tuple(scene.get('rotation_axis', (1, 1, 1)))
        self._depth = int(scene.get('render_depth', -100))
        self._progress = 0.0
        self._paused = False
        self._slow = False
        self._fast = False
        self._ticks = 0
        self._closed = False
        print('[思索] PonderUI.__init__ itemId=%s scene=%s' % (self.itemId, bool(self.scene)))

    def _get(self, path):
        # 模板控件(@xxx)在不同版本里可能保留或省略后缀，两种路径都尝试一次
        for p in (path, path.split('@', 1)[0]):
            try:
                node = self.GetBaseUIControl(p)
            except Exception:
                node = None
            if node:
                return node
        return None

    def Create(self):
        print('[思索] PonderUI.Create 开始')
        try:
            node = self._get(TITLE_PATH)
            if node:
                text = (self.scene or {}).get('title', '思索')
                lab = node.asLabel()
                try:
                    lab.SetText(text)
                except Exception:
                    lab.SetLabelText(text)
        except Exception as e:
            print('[思索] 标题设置失败: %s' % e)
        try:
            node = self._get(ITEM_PATH)
            if node and self.itemId:
                node.asItemRenderer().SetUiItem(self.itemId, 0)
        except Exception as e:
            print('[思索] 物品图标设置失败: %s' % e)
        self._bind(BTN_CLOSE, self.OnClose, '关闭')
        self._bind(BTN_PAUSE, self.OnPause, '暂停')
        self._bind(BTN_REPLAY, self.OnReplay, '重播')
        self._bind(BTN_NEXT, self.OnNext, '快进')
        self._bind(BTN_SLOW, self.OnSlow, '慢速')
        self._bind(SEEK_PATH, self.OnProgressDrag, '进度条拖动')
        self._renderDoll()
        ns = clientApi.GetEngineNamespace()
        engine = clientApi.GetEngineSystemName()
        for event, func in (('MouseWheelClientEvent', self.OnMouseWheel),
                            ('OnScriptTickClient', self.Tick)):
            try:
                self.ListenForEvent(ns, engine, event, self, func)
                print('[思索] 监听 %s 成功' % event)
            except Exception as e:
                print('[思索] 监听 %s 失败: %s' % (event, e))
        print('[思索] PonderUI.Create 完成')

    def _bind(self, path, handler, label=''):
        node = self._get(path)
        if node is None:
            print('[思索] 绑定失败(控件不存在): %s %s' % (label, path))
            return False
        try:
            btn = node.asButton()
            if btn is None:
                print('[思索] 绑定失败(不是按钮): %s %s' % (label, path))
                return False
            btn.AddTouchEventParams({'isSwallow': True})
            btn.SetButtonTouchUpCallback(handler)
            print('[思索] 绑定成功: %s' % label)
            return True
        except Exception as e:
            print('[思索] 绑定异常: %s %s -> %s' % (label, path, e))
            return False

    def _renderDoll(self):
        if self.doll is None:
            node = self._get(DOLL_PATH)
            if node is None:
                print('[思索] 纸娃娃控件不存在: %s' % DOLL_PATH)
                return
            try:
                self.doll = node.asNeteasePaperDoll()
            except Exception as e:
                print('[思索] 纸娃娃控件转换失败: %s' % e)
                self.doll = None
        if self.doll is None:
            print('[思索] 纸娃娃不可用')
            return
        try:
            self.doll.RenderEntity({
                'entity_identifier': modConfig.PonderEntity,
                'scale': self._scale,
                'render_depth': self._depth,
                'init_rot_x': self._rotX,
                'init_rot_y': self._rotY,
                'init_rot_z': self._rotZ,
                'rotation_axis': self._axis,
            })
            print('[思索] 纸娃娃渲染 scale=%s rot=(%s,%s,%s)' % (
                self._scale, self._rotX, self._rotY, self._rotZ))
        except Exception as e:
            print('[思索] 纸娃娃渲染失败: %s' % e)

    def _setProgress(self, value):
        self._progress = max(0.0, min(1.0, float(value)))
        node = self._get(FILL_PATH)
        if node is None:
            print('[思索] 进度填充控件不存在: %s' % FILL_PATH)
            return
        try:
            node.asImage().SetSpriteClipRatio(round(1.0 - self._progress, 3))
        except Exception as e:
            print('[思索] 进度条刷新失败: %s' % e)

    def OnClose(self, args=None):
        print('[思索] 关闭按钮/ESC 触发')
        if self._closed:
            return True
        self._closed = True
        try:
            clientApi.PopScreen()
        except Exception as e:
            print('[思索] 关闭失败: %s' % e)
        return True

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, '#ponder_close')
    def OnCloseBinding(self, args=None):
        # 供 ESC(button_mappings) 派发的 #ponder_close 使用，与显式绑定共用幂等逻辑
        return self.OnClose(args)

    def OnPause(self, args=None):
        self._paused = not self._paused
        print('[思索] 暂停 -> %s' % self._paused)
        return True

    def OnReplay(self, args=None):
        self._progress = 0.0
        self._paused = False
        self._fast = False
        self._setProgress(0.0)
        print('[思索] 重播: 进度归零')
        return True

    def OnNext(self, args=None):
        self._fast = not self._fast
        print('[思索] 快进 -> %s' % self._fast)
        return True

    def OnSlow(self, args=None):
        self._slow = not self._slow
        print('[思索] 慢速 -> %s' % self._slow)
        return True

    def OnProgressDrag(self, args=None):
        print('[思索] 进度条拖动')
        try:
            node = self._get(PROGRESS_PATH)
            if node is None:
                return True
            x = args.get('TouchPosX') if isinstance(args, dict) else None
            if x is None:
                try:
                    comp = clientApi.GetEngineCompFactory().CreateActorMotion(
                        clientApi.GetLocalPlayerId())
                    mouse = comp.GetMousePosition()
                    if mouse:
                        x = mouse[0]
                except Exception:
                    x = None
            if x is None:
                return True
            gx = node.GetGlobalPosition()[0]
            width = node.GetSize()[0]
            if width <= 0:
                return True
            self._setProgress((float(x) - gx) / float(width))
        except Exception as e:
            print('[思索] 进度条拖动失败: %s' % e)
        return True

    def OnMouseWheel(self, args=None):
        try:
            direction = (args or {}).get('direction', 0)
            step = 15.0 if direction == 1 else -15.0
            if 1 in self._axis:
                self._rotY = (self._rotY + step) % 360.0
            if 0 in self._axis:
                self._rotX = (self._rotX + step) % 360.0
            self._renderDoll()
        except Exception as e:
            print('[思索] 滚轮旋转失败: %s' % e)

    def Destroy(self):
        self.doll = None
        ns = clientApi.GetEngineNamespace()
        engine = clientApi.GetEngineSystemName()
        for event, func in (('MouseWheelClientEvent', self.OnMouseWheel),
                            ('OnScriptTickClient', self.Tick)):
            try:
                self.UnListenForEvent(ns, engine, event, self, func)
            except Exception:
                pass

    def OnActive(self):
        pass

    def OnDeactive(self):
        pass

    def Update(self):
        pass

    def Tick(self, args=None):
        if self._paused or self._closed:
            return
        self._ticks += 1
        if self._progress >= 1.0:
            return
        step = 0.004 if self._slow else (0.03 if self._fast else 0.012)
        self._setProgress(self._progress + step)
        # 场景动画由实体自带的 loop 动画驱动，这里不再重复 RenderEntity，
        # 否则会覆盖纸娃娃 freedom_gesture 的自由拖拽角度。
