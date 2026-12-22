# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Immutable Pydantic models shared by Orbit AI providers and applications."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, JsonValue, model_validator

NonEmptyText = Annotated[str, Field(min_length=1, max_length=16_384)]
ModelIdentifier = Annotated[str, Field(min_length=1, max_length=256)]
TokenCount = Annotated[int, Field(ge=0, le=2_147_483_647)]


class ModelCapability(StrEnum):
    """A behavior that a model adapter explicitly supports."""

    CHAT = "chat"
    STREAMING = "streaming"
    TOOL_CALLING = "tool_calling"
    STRUCTURED_OUTPUT = "structured_output"
    IMAGE_INPUT = "image_input"


class AIModel(BaseModel):
    """Describe a provider model and the capabilities it advertises."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    provider: Annotated[str, Field(min_length=1, max_length=128)]
    model_id: ModelIdentifier
    display_name: Annotated[str, Field(min_length=1, max_length=256)]
    context_window: Annotated[int, Field(gt=0, le=10_000_000)]
    capabilities: frozenset[ModelCapability]


class MessageRole(StrEnum):
    """Role assigned to one chat message."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class ToolChoice(StrEnum):
    """How a model may use the request's declared tools."""

    NONE = "none"
    AUTO = "auto"
    REQUIRED = "required"


class AIToolCall(BaseModel):
    """A model request to invoke one named application tool."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    call_id: Annotated[str, Field(min_length=1, max_length=256)]
    name: Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")]
    arguments: dict[str, JsonValue]


class AIToolDefinition(BaseModel):
    """Application-owned tool declaration passed to a model adapter."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    name: Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")]
    description: Annotated[str, Field(min_length=1, max_length=1024)]
    input_schema: dict[str, JsonValue]


class AIMessage(BaseModel):
    """Provider-neutral text message, tool result, or assistant tool-call request."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    role: MessageRole
    content: Annotated[str, Field(max_length=16_384)] = ""
    name: Annotated[str, Field(min_length=1, max_length=128)] | None = None
    tool_call_id: Annotated[str, Field(min_length=1, max_length=256)] | None = None
    tool_calls: Annotated[tuple[AIToolCall, ...], Field(max_length=128)] = ()

    @model_validator(mode="after")
    def _check_role_content_and_tools(self) -> AIMessage:
        if self.role is MessageRole.TOOL:
            if self.tool_call_id is None or self.tool_calls:
                raise ValueError(
                    "tool messages need one tool_call_id and cannot contain tool_calls"
                )
        elif self.tool_call_id is not None:
            raise ValueError("tool_call_id is only valid on tool messages")
        if self.tool_calls and self.role is not MessageRole.ASSISTANT:
            raise ValueError("only assistant messages may request tool calls")
        if not self.content and not self.tool_calls:
            raise ValueError("a message needs content or assistant tool calls")
        return self


class FinishReason(StrEnum):
    """Normalized reason a model stopped producing a response."""

    STOP = "stop"
    LENGTH = "length"
    TOOL_CALL = "tool_call"
    CONTENT_FILTER = "content_filter"
    OTHER = "other"


class ResponseFormat(StrEnum):
    """Requested response representation supported by a model adapter."""

    TEXT = "text"
    JSON = "json"


class GenerationOptions(BaseModel):
    """Provider-neutral generation controls with explicit numeric bounds."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    temperature: Annotated[float, Field(ge=0.0, le=2.0)] | None = None
    top_p: Annotated[float, Field(gt=0.0, le=1.0)] | None = None
    max_output_tokens: Annotated[int, Field(gt=0, le=2_147_483_647)] | None = None
    stop_sequences: Annotated[tuple[NonEmptyText, ...], Field(max_length=16)] = ()


class ChatRequest(BaseModel):
    """One bounded chat request independent of a provider's wire format."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    model_id: ModelIdentifier
    messages: Annotated[tuple[AIMessage, ...], Field(min_length=1, max_length=512)]
    options: GenerationOptions = Field(default_factory=GenerationOptions)
    response_format: ResponseFormat = ResponseFormat.TEXT
    tools: Annotated[tuple[AIToolDefinition, ...], Field(max_length=128)] = ()
    tool_choice: ToolChoice = ToolChoice.AUTO
    request_id: UUID | None = None

    @model_validator(mode="after")
    def _required_tool_needs_declarations(self) -> ChatRequest:
        if self.tool_choice is ToolChoice.REQUIRED and not self.tools:
            raise ValueError("required tool choice needs at least one declared tool")
        return self


class TokenUsage(BaseModel):
    """Normalized token counts returned by a provider when available."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    input_tokens: TokenCount
    output_tokens: TokenCount
    total_tokens: TokenCount

    @model_validator(mode="after")
    def _check_total(self) -> TokenUsage:
        if self.total_tokens != self.input_tokens + self.output_tokens:
            raise ValueError("total_tokens must equal input_tokens plus output_tokens")
        return self


class ChatResponse(BaseModel):
    """Normalized assistant response with provider-neutral usage and stop information."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    response_id: Annotated[str, Field(min_length=1, max_length=256)]
    model_id: ModelIdentifier
    message: AIMessage
    finish_reason: FinishReason
    usage: TokenUsage | None = None
    created_at: datetime | None = None

    @model_validator(mode="after")
    def _assistant_message_only(self) -> ChatResponse:
        if self.message.role is not MessageRole.ASSISTANT:
            raise ValueError("chat responses must contain an assistant message")
        return self


class ChatStreamEvent(BaseModel):
    """One ordered text or completion event from a streaming chat response."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    response_id: Annotated[str, Field(min_length=1, max_length=256)]
    model_id: ModelIdentifier
    sequence: Annotated[int, Field(ge=0, le=2_147_483_647)]
    text_delta: Annotated[str, Field(max_length=16_384)] = ""
    finish_reason: FinishReason | None = None

    @model_validator(mode="after")
    def _event_has_content_or_finish(self) -> ChatStreamEvent:
        if not self.text_delta and self.finish_reason is None:
            raise ValueError("a stream event must contain text or a finish reason")
        return self
