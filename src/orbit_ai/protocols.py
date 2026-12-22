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
"""Structural interfaces implemented by provider and runtime adapters."""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence
from typing import Protocol, runtime_checkable

from orbit_ai.models import AIModel, ChatRequest, ChatResponse, ChatStreamEvent


@runtime_checkable
class ChatModel(Protocol):
    """One asynchronous chat model that accepts and returns shared Orbit AI contracts."""

    @property
    def info(self) -> AIModel:
        """Return the provider-neutral description of this model."""

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """Generate one response; implementations must honor cancellation."""


@runtime_checkable
class StreamingChatModel(ChatModel, Protocol):
    """A chat model that can stream ordered text and completion events."""

    def stream(self, request: ChatRequest) -> AsyncIterator[ChatStreamEvent]:
        """Return an async iterator; closing it must release request resources."""


@runtime_checkable
class ModelProvider(Protocol):
    """Discover and construct chat models exposed by one provider adapter."""

    @property
    def name(self) -> str:
        """Return a stable provider identifier such as ``openai``."""

    def list_models(self) -> Sequence[AIModel]:
        """Return locally known model metadata without making a network request."""

    def get_model(self, model_id: str) -> ChatModel:
        """Return a configured model adapter or raise a normalized ``AIError``."""
