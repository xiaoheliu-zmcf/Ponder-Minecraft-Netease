# -*- coding: utf-8 -*-
#作者: 追梦次方-Studio

"""
[版权声明]
本项目的所有版权归追梦次方-Studio所有
[警告]
如果你能看到该脚本的明文,且不属于团队成员,说明你通过反编译手段或通过其他手段获取了该项目的脚本源代码,版权归追梦次方-Studio所有,请立即删除.
请不要洗稿或二次打包并发布,该行为侵犯了我方的著作权属于违法行为
"""

import mod.server.extraServerApi as serverApi
ServerSystem = serverApi.GetServerSystemCls()
from ..modCommon import modConfig


class CreatePonderServerSystem(ServerSystem):
    def __init__(self, namespace, systemName):
        ServerSystem.__init__(self, namespace, systemName)

    def OnTickServer(self):
        pass

    def Update(self):
        pass

    def Destroy(self):
        pass
