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
"""Provider-neutral AI contracts and shared Pydantic types."""

from orbit_ai.errors import AIError, AIErrorCode, AIErrorInfo
from orbit_ai.models import (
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
    ToolChoice,
    TokenUsage,
)
from orbit_ai.protocols import ChatModel, ModelProvider, StreamingChatModel

__version__ = "0.1.0a1"

__all__ = [
    "AIError",
    "AIErrorCode",
    "AIErrorInfo",
    "AIMessage",
    "AIModel",
    "AIToolCall",
    "AIToolDefinition",
    "ChatModel",
    "ChatRequest",
    "ChatResponse",
    "ChatStreamEvent",
    "FinishReason",
    "GenerationOptions",
    "MessageRole",
    "ModelCapability",
    "ModelProvider",
    "ResponseFormat",
    "StreamingChatModel",
    "ToolChoice",
    "TokenUsage",
    "__version__",
]
