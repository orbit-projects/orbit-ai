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

"""Regression coverage for public Pydantic contracts and structural interfaces."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from orbit_ai import (
    AIError,
    AIErrorCode,
    AIErrorInfo,
    AIMessage,
    AIModel,
    AIToolCall,
    AIToolDefinition,
    ChatRequest,
    ChatResponse,
    ChatStreamEvent,
    FinishReason,
    GenerationOptions,
    MessageRole,
    ModelCapability,
    ResponseFormat,
    TokenUsage,
    ToolChoice,
)


def test_chat_request_is_a_frozen_provider_neutral_model() -> None:
    request = ChatRequest(
        model_id="test-model",
        messages=(AIMessage(role=MessageRole.USER, content="Hi"),),
        options=GenerationOptions(temperature=0.4, max_output_tokens=64),
        response_format=ResponseFormat.JSON,
    )

    assert request.model_id == "test-model"
    assert request.options.max_output_tokens == 64
    with pytest.raises(ValidationError):
        attribute = "model_id"
        setattr(request, attribute, "changed")


def test_chat_request_rejects_empty_messages_and_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        ChatRequest(model_id="test-model", messages=())

    with pytest.raises(ValidationError):
        ChatRequest.model_validate(
            {
                "model_id": "test-model",
                "messages": (AIMessage(role=MessageRole.USER, content="Hi"),),
                "token": 3,
            }
        )


def test_model_capabilities_are_explicit_and_immutable() -> None:
    model = AIModel(
        provider="fake",
        model_id="small-chat",
        display_name="Fake Small Chat",
        context_window=4096,
        capabilities=frozenset({ModelCapability.CHAT, ModelCapability.STREAMING}),
    )

    assert ModelCapability.STREAMING in model.capabilities
    with pytest.raises(ValidationError):
        attribute = "context_window"
        setattr(model, attribute, 0)


def test_token_usage_requires_a_consistent_total() -> None:
    usage = TokenUsage(input_tokens=12, output_tokens=5, total_tokens=17)
    assert usage.total_tokens == 17

    with pytest.raises(ValidationError, match="total_tokens"):
        TokenUsage(input_tokens=12, output_tokens=5, total_tokens=16)


def test_chat_response_requires_an_assistant_message() -> None:
    response = ChatResponse(
        response_id="resp-1",
        model_id="small-chat",
        message=AIMessage(role=MessageRole.ASSISTANT, content="Hello"),
        finish_reason=FinishReason.STOP,
        usage=TokenUsage(input_tokens=1, output_tokens=1, total_tokens=2),
        created_at=datetime(2026, 12, 22, tzinfo=UTC),
    )
    assert response.message.content == "Hello"

    with pytest.raises(ValidationError, match="assistant message"):
        ChatResponse(
            response_id="resp-2",
            model_id="small-chat",
            message=AIMessage(role=MessageRole.TOOL, content="result", tool_call_id="call-1"),
            finish_reason=FinishReason.STOP,
        )


def test_stream_event_must_have_text_or_a_finish_reason() -> None:
    event = ChatStreamEvent(
        response_id="resp-1",
        model_id="small-chat",
        sequence=0,
        text_delta="Hello",
    )
    assert event.sequence == 0

    with pytest.raises(ValidationError, match="text or a finish reason"):
        ChatStreamEvent(response_id="resp-1", model_id="small-chat", sequence=1)


def test_tool_requests_are_typed_and_required_choice_needs_a_tool() -> None:
    definition = AIToolDefinition(
        name="lookup_order",
        description="Look up an order by its public identifier.",
        input_schema={"type": "object", "properties": {"order_id": {"type": "string"}}},
    )
    request = ChatRequest(
        model_id="small-chat",
        messages=(AIMessage(role=MessageRole.USER, content="Find order 123"),),
        tools=(definition,),
        tool_choice=ToolChoice.REQUIRED,
    )
    call = AIToolCall(call_id="call-1", name="lookup_order", arguments={"order_id": "123"})
    assistant_message = AIMessage(role=MessageRole.ASSISTANT, tool_calls=(call,))

    assert request.tools[0].name == "lookup_order"
    assert assistant_message.tool_calls == (call,)
    with pytest.raises(ValidationError, match="at least one declared tool"):
        ChatRequest(
            model_id="small-chat",
            messages=(AIMessage(role=MessageRole.USER, content="Use a tool"),),
            tool_choice=ToolChoice.REQUIRED,
        )


def test_provider_errors_are_normalized_and_sanitized() -> None:
    error = AIError(
        AIErrorInfo(
            code=AIErrorCode.RATE_LIMITED,
            message="The model provider is rate limiting requests.",
            retryable=True,
        )
    )
    assert str(error) == "The model provider is rate limiting requests."
    assert error.info.retryable
