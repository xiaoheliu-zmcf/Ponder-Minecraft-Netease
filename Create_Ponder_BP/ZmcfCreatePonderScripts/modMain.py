# -*- coding: utf-8 -*-
#作者: 追梦次方-Studio
from mod.common.mod import Mod
import mod.client.extraClientApi as clientApi
import mod.server.extraServerApi as serverApi
from .modCommon import modConfig


@Mod.Binding(name=modConfig.ModName, version=modConfig.ModVersion)
class ZmcfCreatePonderScript(object):
    def __init__(self):
        pass

    @Mod.InitServer()
    def InitServer(self):
        serverApi.RegisterSystem(
            modConfig.ModName,
            modConfig.ServerSystemName,
            modConfig.ServerClassPath
        )

    @Mod.DestroyServer()
    def DestroyServer(self):
        pass

    @Mod.InitClient()
    def InitClient(self):
        clientApi.RegisterSystem(
            modConfig.ModName,
            modConfig.ClientSystemName,
            modConfig.ClientClassPath
        )

    @Mod.DestroyClient()
    def DestroyClient(self):
        pass
