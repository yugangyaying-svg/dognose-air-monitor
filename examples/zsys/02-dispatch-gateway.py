"""唯一写网关示意（教学版，已脱敏）。

所有设备写操作收敛到一条链路：
dry-run（默认）→ 白名单 → 冲突仲裁 → 唯一 writer → 写后回读 → 审计。
"""


def dispatch(member, action, *, source="api", dry_run=None, value=None):
    """下发的统一入口。member 形如 'device#channel'。"""
    if dry_run is None:
        dry_run = cfg["dry_run_global"]        # 默认模拟，零真实写

    if member not in cfg["allowlist"]:
        return {"status": "blocked"}           # 白名单外直接拒绝

    if in_conflict_window(member):
        return {"status": "deferred"}          # 冲突窗内延后或仲裁

    if dry_run:
        audit(member, action, value, "simulated")
        return {"status": "simulated"}         # 只落审计，不真写

    result = writer(member, action, value)     # 唯一 writer
    readback = writer_read(member)             # 写后明文回读
    audit(member, action, value, result, readback)
    return {"status": "ok", "readback": readback}


# --- 以下为占位实现，真实项目由内核提供 ---
cfg = {"dry_run_global": True, "allowlist": []}


def in_conflict_window(member):
    return False


def writer(member, action, value):
    return True


def writer_read(member):
    return None


def audit(*args):
    pass
