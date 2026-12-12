from collections.abc import Mapping, Sequence

from litellm.litellm_core_utils.url_utils import ensure_api_route
from litellm.llms.anthropic.chat.transformation import AnthropicConfig
from litellm.llms.base_llm.chat.transformation import BaseConfig
from litellm.llms.command_code.common_utils import (
    COMMAND_CODE_MESSAGES_ENDPOINT,
    command_code_api_base,
    command_code_api_key,
    command_code_endpoint,
    with_command_code_zdr_header,
)
from litellm.llms.openai_like.chat.transformation import OpenAILikeChatConfig
from litellm.types.llms.openai import AllMessageValues


class CommandCodeChatConfig(OpenAILikeChatConfig):
    @property
    def custom_llm_provider(self) -> str:
        return "command_code"

    def _get_openai_compatible_provider_info(
        self,
        api_base: str | None,
        api_key: str | None,
    ) -> tuple[str, str | None]:
        return command_code_api_base(api_base), command_code_api_key(api_key)

    def validate_environment(
        self,
        headers: Mapping[str, object],
        model: str,
        messages: Sequence[AllMessageValues],
        optional_params: Mapping[str, object],
        litellm_params: Mapping[str, object],
        api_key: str | None = None,
        api_base: str | None = None,
    ) -> dict[str, object]:  # mutable-ok: protocol handlers mutate the returned request and headers
        return with_command_code_zdr_header(
            super().validate_environment(  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]  # legacy OpenAI config takes untyped mappings
                headers=dict(headers),
                model=model,
                messages=list(messages),
                optional_params=dict(optional_params),
                litellm_params=dict(litellm_params),
                api_key=command_code_api_key(api_key),
                api_base=api_base,
            )
        )

    def get_complete_url(
        self,
        api_base: str | None,
        api_key: str | None,
        model: str,
        optional_params: Mapping[str, object],
        litellm_params: Mapping[str, object],
        stream: bool | None = None,
    ) -> str:
        return ensure_api_route(command_code_api_base(api_base), "chat/completions")


class CommandCodeMessagesChatConfig(AnthropicConfig):
    @property
    def custom_llm_provider(self) -> str:
        return "command_code"

    def should_strip_billing_metadata(self) -> bool:
        return True

    def get_complete_url(
        self,
        api_base: str | None,
        api_key: str | None,
        model: str,
        optional_params: Mapping[str, object],
        litellm_params: Mapping[str, object],
        stream: bool | None = None,
    ) -> str:
        return ensure_api_route(command_code_api_base(api_base), "messages")

    def validate_environment(
        self,
        headers: Mapping[str, object],
        model: str,
        messages: Sequence[AllMessageValues],
        optional_params: Mapping[str, object],
        litellm_params: Mapping[str, object],
        api_key: str | None = None,
        api_base: str | None = None,
    ) -> dict[str, object]:  # mutable-ok: protocol handlers mutate the returned request and headers
        return with_command_code_zdr_header(
            super().validate_environment(  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]  # legacy Anthropic config takes untyped mappings
                headers=dict(headers),  # pyright: ignore[reportArgumentType]  # legacy signature narrows header values to str
                model=model,
                messages=list(messages),
                optional_params=dict(optional_params),
                litellm_params=dict(litellm_params),
                api_key=command_code_api_key(api_key),
                api_base=api_base,
            )
        )


def command_code_chat_config(model: str) -> BaseConfig:
    if command_code_endpoint(model) == COMMAND_CODE_MESSAGES_ENDPOINT:
        return CommandCodeMessagesChatConfig()
    return CommandCodeChatConfig()
