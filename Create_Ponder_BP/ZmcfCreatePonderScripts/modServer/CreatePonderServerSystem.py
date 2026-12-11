# -*- coding: utf-8 -*-
#作者: 追梦次方-Studio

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
