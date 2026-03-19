from django.core.management.base import BaseCommand
from world.models import Map, NPC, Warp

class Command(BaseCommand):
    help = "初始化世界地图和传送点"

    def handle(self, *args, **options):
        # 1. 创建地图
        map1 = Map.objects.create(
            map_id="birth_01",
            name="降临地",
            map_type="birth",
            desc="玩家初始出生地，有新手引导NPC"
        )
        map2 = Map.objects.create(
            map_id="intro_01",
            name="荣誉回廊",
            map_type="intro",
            desc="游戏背景展示区，暂未放置任何内容"
        )
        map3 = Map.objects.create(
            map_id="battle_01",
            name="魂息殿堂",
            map_type="battle",
            desc="替代“灵堂”，定位为核心战斗区域"
        )
        map4 = Map.objects.create(
            map_id="unopen_01",
            name="城堡花园",
            map_type="unavailable",
            desc="施工中，暂不可用",
            is_open=False
        )
        self.stdout.write(self.style.SUCCESS("地图创建成功！"))

        # 2. 创建NPC
        NPC.objects.create(
            npc_id="npc_01",
            name="引导者",
            map_id=map1,
            dialogue="你醒了？你已经被转换到这个位面了，先熟悉下周围的环境吧……"
        )
        self.stdout.write(self.style.SUCCESS("NPC创建成功！"))

        # 3. 创建传送点
        Warp.objects.create(
            warp_id="warp_01",
            name="城堡花园传送门",
            from_map_id=map1,
            to_map_id=map4,
            status="construction",
            tip_text="道路施工中，暂时无法通行！"
        )
        Warp.objects.create(
            warp_id="warp_02",
            name="荣誉回廊传送门",
            from_map_id=map1,
            to_map_id=map2,
            status="normal",
            tip_text="已传送到荣誉回廊"
        )
        Warp.objects.create(
            warp_id="warp_03",
            name="魂息殿堂传送门",
            from_map_id=map2,
            to_map_id=map3,
            status="normal",
            tip_text="已传送到魂息殿堂"
        )
        Warp.objects.create(
            warp_id="warp_04",
            name="荣誉回廊传送门",
            from_map_id=map3,
            to_map_id=map2,
            status="normal",
            tip_text="已传送到荣誉回廊"
        )
        self.stdout.write(self.style.SUCCESS("传送点创建成功！"))