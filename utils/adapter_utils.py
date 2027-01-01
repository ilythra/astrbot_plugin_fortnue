"""平台适配器兼容工具

统一处理 aiocqhttp、QQ 官方机器人（WebSocket / Webhook）与 Discord 之间的差异：
- 平台名称识别
- 用户数据 key（避免不同平台用户 ID 冲突）
- 头像 URL 提取
"""

from __future__ import annotations

from typing import Any

SUPPORTED_PLATFORMS = (
    "aiocqhttp",
    "qq_official",
    "qq_official_webhook",
    "discord",
)


def get_platform_name(event: Any) -> str:
    """安全获取事件所属的平台适配器 ID。"""
    get_platform_name = getattr(event, "get_platform_name", None)
    if callable(get_platform_name):
        try:
            return str(get_platform_name() or "")
        except Exception:
            pass
    platform_meta = getattr(event, "platform_meta", None)
    return str(getattr(platform_meta, "name", "") or "")


def get_user_key(event: Any, user_id: str | None = None) -> str:
    """生成跨平台唯一的用户数据 key。

    aiocqhttp 保持原有的纯用户 ID 以兼容历史运势数据；
    其他平台使用 ``{platform}:{user_id}``，避免 QQ OpenID、Discord ID 等冲突。
    """
    if user_id is None:
        get_sender_id = getattr(event, "get_sender_id", None)
        user_id = get_sender_id() if callable(get_sender_id) else ""
    uid = str(user_id or "")
    platform = get_platform_name(event)
    if not platform or platform == "aiocqhttp":
        return uid
    return f"{platform}:{uid}"


def _asset_to_url(avatar: Any) -> str | None:
    """将字符串或 Discord Asset 等头像对象转换为 URL。"""
    if avatar is None:
        return None
    if isinstance(avatar, str):
        avatar = avatar.strip()
        return avatar or None

    # discord.Asset：优先请求 256px 的 PNG，避免部分环境下 WebP 解码问题
    replace = getattr(avatar, "replace", None)
    if callable(replace):
        try:
            replaced = replace(size=256, format="png", static_format="png")
            url = getattr(replaced, "url", None)
            if url:
                return str(url)
        except Exception:
            pass

    url = getattr(avatar, "url", None)
    if callable(url):
        try:
            url = url()
        except Exception:
            url = None
    if url:
        return str(url)
    return None


def _get_extra(event: Any, key: str, default: Any = None) -> Any:
    get_extra = getattr(event, "get_extra", None)
    if callable(get_extra):
        try:
            return get_extra(key, default)
        except Exception:
            pass
    return default


def extract_avatar_url(event: Any) -> str | None:
    """从事件中提取平台提供的用户头像 URL。"""
    # 新版 AstrBot 的 QQ 官方适配器会把消息 author.avatar 放入 sender_avatar
    url = _asset_to_url(_get_extra(event, "sender_avatar"))
    if url:
        return url

    message_obj = getattr(event, "message_obj", None)
    raw_message = getattr(message_obj, "raw_message", None)

    # Discord Message: raw.author；Discord Interaction / QQ 官方部分事件: raw.user / raw.author
    candidates = [
        getattr(raw_message, "author", None),
        getattr(raw_message, "user", None),
    ]
    # 部分事件模型将 author 放在原始字典 payload 中
    raw_data = getattr(raw_message, "raw_data", None)
    if isinstance(raw_data, dict):
        data = raw_data.get("d") if isinstance(raw_data.get("d"), dict) else raw_data
        author = data.get("author") if isinstance(data, dict) else None
        if isinstance(author, dict):
            candidates.append(author)

    for target in candidates:
        if not target:
            continue
        for attr in ("display_avatar", "avatar"):
            try:
                avatar = getattr(target, attr, None)
            except Exception:
                avatar = None
            # 字典形式的 author（如原始 payload）
            if avatar is None and isinstance(target, dict):
                avatar = target.get(attr)
            url = _asset_to_url(avatar)
            if url:
                return url
    return None


def resolve_avatar_url(event: Any) -> str | None:
    """解析用户头像 URL，无法获取时返回 None（由调用方使用默认头像）。"""
    url = extract_avatar_url(event)
    if url:
        return url

    platform = get_platform_name(event)
    if platform == "aiocqhttp":
        get_sender_id = getattr(event, "get_sender_id", None)
        user_id = str(get_sender_id() or "") if callable(get_sender_id) else ""
        if user_id:
            return f"https://q1.qlogo.cn/g?b=qq&nk={user_id}&s=640"

    # QQ 官方机器人的 OpenID 无法通过 qlogo 查询头像；若平台未提供则使用默认头像。
    # Discord 的头像由 raw_message.author.display_avatar 提供。
    return None
