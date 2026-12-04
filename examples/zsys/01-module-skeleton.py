"""模块契约骨架（教学版，已脱敏）。

演示一个可插拔模块如何接入微内核：实现统一生命周期接口，
模块间不互相 import 业务，只经内核的事件 / 策略 / 动作交互。
"""


class Module:
    name = "demo"
    version = "0.1.0"
    depends = []

    def setup(self, core):
        """加载阶段：建表、订阅事件（此处只演示结构）。"""
        self.core = core

    def register_routes(self, router):
        """注册 HTTP 路由。"""
        router.add("GET", "/api/v1/demo/status", self._handle_status)

    def register_jobs(self, scheduler):
        """注册定时任务。"""
        scheduler.add_job("demo_tick", interval_s=60, func=self._tick)

    def webui(self):
        """返回 UI 片段，由壳页注入。"""
        return {"id": self.name, "title": "Demo", "html": "", "js": ""}

    def start(self):
        pass

    def stop(self):
        pass

    # --- 内部实现省略 ---
    def _handle_status(self):
        return {"status": "ok"}

    def _tick(self):
        pass
