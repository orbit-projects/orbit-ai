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
"""Provider-neutral AI failures with safe, bounded messages."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class AIErrorCode(StrEnum):
    """Stable categories that adapters can map into without exposing vendor details."""

    INVALID_REQUEST = "invalid_request"
    AUTHENTICATION = "authentication"
    PERMISSION = "permission"
    RATE_LIMITED = "rate_limited"
    TIMEOUT = "timeout"
    UNAVAILABLE = "unavailable"
    CONTENT_REJECTED = "content_rejected"
    RESPONSE_INVALID = "response_invalid"
    INTERNAL = "internal"


class AIErrorInfo(BaseModel):
    """Safe error data for logs, API responses, and structured diagnostics."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    code: AIErrorCode
    message: Annotated[str, Field(min_length=1, max_length=512)]
    retryable: bool = False


class AIError(Exception):
    """A normalized AI operation failure that omits raw provider response details."""

    def __init__(self, info: AIErrorInfo) -> None:
        """Create one public error from already sanitized, validated information."""
        self.info = info
        super().__init__(info.message)
