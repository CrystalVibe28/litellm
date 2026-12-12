from collections.abc import Mapping
from typing import Final

from pydantic import TypeAdapter

from litellm.secret_managers.main import get_secret_str

COMMAND_CODE_API_BASE: Final = "https://api.commandcode.ai/provider/v1"
COMMAND_CODE_ZDR_HEADER: Final = "x-cmd-zdr"
COMMAND_CODE_MESSAGES_ENDPOINT: Final = "/v1/messages"
_CHAT_COMPLETIONS_ENDPOINT: Final = "/v1/chat/completions"
_MESSAGES_ONLY_MODEL_PREFIX: Final = "claude-"
_ZDR_ENABLED_VALUES: Final = frozenset({"1", "true"})


def command_code_api_key(api_key: str | None = None) -> str | None:
    return api_key or get_secret_str("COMMAND_CODE_API_KEY")


def command_code_api_base(api_base: str | None = None) -> str:
    return (api_base or get_secret_str("COMMAND_CODE_API_BASE") or COMMAND_CODE_API_BASE).rstrip("/")


def command_code_endpoint(model: str) -> str:
    import litellm

    name: Final = model.removeprefix("command_code/")
    raw: Final[object] = litellm.model_cost.get(  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]  # legacy mutable catalog, validated below
        f"command_code/{name}", {}
    )
    endpoints: Final = TypeAdapter(tuple[str, ...]).validate_python(
        TypeAdapter(Mapping[str, object]).validate_python(raw).get("supported_endpoints") or ()
    )
    if endpoints:
        return endpoints[0]
    return (
        COMMAND_CODE_MESSAGES_ENDPOINT if name.startswith(_MESSAGES_ONLY_MODEL_PREFIX) else _CHAT_COMPLETIONS_ENDPOINT
    )


def with_command_code_zdr_header(
    headers: Mapping[str, object],
) -> dict[str, object]:  # mutable-ok: HTTP handlers update the request headers in place
    zdr_enabled: Final = any(
        str(value).strip().lower() in _ZDR_ENABLED_VALUES
        for name, value in headers.items()
        if name.lower() == COMMAND_CODE_ZDR_HEADER
    )
    other_headers: Final = {name: value for name, value in headers.items() if name.lower() != COMMAND_CODE_ZDR_HEADER}
    return {**other_headers, **({COMMAND_CODE_ZDR_HEADER: "1"} if zdr_enabled else {})}
