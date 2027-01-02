"""Declarative Google Antigravity SDK Security & Growth Guardian configuration.

Implements the `google-antigravity` SDK patterns:
- Gemini 4 (`gemini-4-hydrogen`) default orchestration model
- 9-tier deterministic `google.antigravity.hooks.policy` rules (`workspace_only`,
  `confirm_run_command`, destructive command `deny` predicate, read-only `allow`)
- `OnToolErrorHook` self-healing recovery guidance
- Streamable HTTP Linear MCP server (`https://mcp.linear.app/mcp`) with an
  explicit `enabled_tools` allowlist to mitigate MCP tool-injection risks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

try:
    from google.antigravity import LocalAgentConfig, types
    from google.antigravity.hooks import OnToolErrorHook, policy

    ANTIGRAVITY_SDK_AVAILABLE = True
except ImportError:  # pragma: no cover - lightweight fallback for serverless runtimes
    ANTIGRAVITY_SDK_AVAILABLE = False

    @dataclass(frozen=True)
    class _FallbackPolicyRule:
        action: str
        target: Any
        reason: str = ""
        when: Optional[Callable[[Any], bool]] = None

    class _FallbackPolicyNamespace:
        @staticmethod
        def workspace_only(workspace: Path) -> _FallbackPolicyRule:
            return _FallbackPolicyRule(action="workspace_only", target=str(workspace))

        @staticmethod
        def confirm_run_command() -> _FallbackPolicyRule:
            return _FallbackPolicyRule(action="ask", target="run_command")

        @staticmethod
        def deny(
            tool_name: str,
            *,
            when: Optional[Callable[[Any], bool]] = None,
            reason: str = "",
        ) -> _FallbackPolicyRule:
            return _FallbackPolicyRule(
                action="deny", target=tool_name, reason=reason, when=when
            )

        @staticmethod
        def allow(tool_names: List[str]) -> _FallbackPolicyRule:
            return _FallbackPolicyRule(action="allow", target=list(tool_names))

    @dataclass(frozen=True)
    class _FallbackMcpStreamableHttpServer:
        url: str
        headers: Dict[str, str] = field(default_factory=dict)
        enabled_tools: List[str] = field(default_factory=list)
        timeout: float = 30.0

    class _FallbackTypesNamespace:
        McpStreamableHttpServer = _FallbackMcpStreamableHttpServer

    @dataclass(frozen=True)
    class OnToolErrorHook:  # type: ignore[no-redef]
        handler: Callable[[Any], Dict[str, str]]

    @dataclass(frozen=True)
    class LocalAgentConfig:  # type: ignore[no-redef]
        model: str
        workspace: str
        system_instruction: str
        policies: List[Any] = field(default_factory=list)
        hooks: List[Any] = field(default_factory=list)
        mcp_servers: Dict[str, Any] = field(default_factory=dict)

    policy = _FallbackPolicyNamespace()  # type: ignore[assignment]
    types = _FallbackTypesNamespace()  # type: ignore[assignment]


DEFAULT_GUARDIAN_MODEL = "gemini-4-hydrogen"
LINEAR_MCP_URL = "https://mcp.linear.app/mcp"
LINEAR_ALLOWED_MCP_TOOLS: List[str] = [
    "list_issues",
    "get_issue",
    "create_issue",
    "update_issue",
    "list_projects",
]

_BLOCKED_SHELL_SUBSTRINGS = (
    "rm -rf",
    "git push --force",
    "git push -f",
    "git reset --hard",
    "/opt/antigravity/tokens",
    "sudo rm",
    "chmod 777",
)


def _extract_command_text(ctx: Any) -> str:
    args = getattr(ctx, "tool_args", None)
    if isinstance(args, dict):
        raw = args.get("command") or args.get("CommandLine") or ""
        return str(raw).lower()
    if isinstance(ctx, dict):
        raw = ctx.get("command") or ctx.get("CommandLine") or ""
        return str(raw).lower()
    return str(ctx or "").lower()


def is_destructive_shell_call(ctx: Any) -> bool:
    """9-tier policy predicate blocking destructive or secret-reading shell calls."""
    cmd = _extract_command_text(ctx)
    return any(pattern in cmd for pattern in _BLOCKED_SHELL_SUBSTRINGS)


def guardian_tool_error_hook(ctx: Any) -> Dict[str, str]:
    """Structured `OnToolErrorHook` recovery advice keeping recursive heals non-fatal."""
    tool_name = getattr(ctx, "tool_name", None) or "unknown_tool"
    error_text = str(getattr(ctx, "error", "unspecified tool error"))[:240]
    return {
        "recovery_hint": (
            f"Tool '{tool_name}' failed ({error_text}). Re-verify file paths inside "
            "the workspace boundary and fall back to read-only inspection before retrying."
        )
    }


def build_linear_mcp_server(bearer_token: Optional[str] = None) -> Any:
    """Configure Linear Streamable HTTP MCP with explicit `enabled_tools` allowlist."""
    headers: Dict[str, str] = {}
    if bearer_token and bearer_token.strip():
        headers["Authorization"] = f"Bearer {bearer_token.strip()}"
    return types.McpStreamableHttpServer(
        url=LINEAR_MCP_URL,
        headers=headers,
        enabled_tools=list(LINEAR_ALLOWED_MCP_TOOLS),
        timeout=30.0,
    )


def is_unconsented_workspace_smart_call(ctx: Any) -> bool:
    """Block cross-Workspace or external-product smart calls lacking explicit consent.

    Mirrors Google Workspace's 3-tier independent smart feature controls and
    regional opt-in defaults (OFF by default in EEA, UK, Switzerland, and Japan).
    """
    args = getattr(ctx, "tool_args", None)
    data = args if isinstance(args, dict) else (ctx if isinstance(ctx, dict) else {})
    if not data:
        return False
    capability = str(data.get("smart_capability") or "").strip()
    if not capability:
        return False
    try:
        from backend.data.smart_features import (
            evaluate_capability,
            resolve_regional_defaults,
        )
    except ImportError:
        from data.smart_features import (
            evaluate_capability,
            resolve_regional_defaults,
        )

    region = str(data.get("region") or "US")
    account_type = str(data.get("account_type") or "personal")
    if account_type not in ("personal", "work_or_school"):
        account_type = "personal"
    defaults = resolve_regional_defaults(region=region, account_type=account_type)  # type: ignore[arg-type]
    settings = dict(defaults["settings"])
    supplied = data.get("smart_feature_settings")
    if isinstance(supplied, dict):
        for k in settings:
            if k in supplied:
                settings[k] = bool(supplied[k])
    waa = bool(
        data.get(
            "web_and_app_activity",
            defaults["additional_controls"]["web_and_app_activity"],
        )
    )
    dma = bool(
        data.get(
            "dma_linked_services",
            defaults["additional_controls"]["dma_linked_services"],
        )
    )
    result = evaluate_capability(
        capability,
        settings=settings,
        region=region,
        account_type=account_type,  # type: ignore[arg-type]
        web_and_app_activity=waa,
        dma_linked_services=dma,
    )
    return not bool(result.get("allowed", False))


def build_guardian_safety_policies(workspace: Path) -> List[Any]:
    """Build deterministic 9-tier safety policies for autonomous recursive healing."""
    resolved = workspace.resolve()
    return [
        policy.workspace_only(resolved),
        policy.confirm_run_command(),
        policy.deny(
            "run_command",
            when=is_destructive_shell_call,
            reason=(
                "Destructive git/filesystem or credential-token access blocked by "
                "ejesse.com Antigravity Guardian 9-tier safety policy."
            ),
        ),
        policy.deny(
            "workspace_smart_action",
            when=is_unconsented_workspace_smart_call,
            reason=(
                "Google Workspace smart-feature action blocked: required independent "
                "consent toggle or regional opt-in (EEA/UK/CH/JP) is not active."
            ),
        ),
        policy.allow(["view_file", "grep_search", "find_by_name"]),
    ]


def build_guardian_agent_config(
    workspace: Path,
    *,
    linear_token: Optional[str] = None,
    model: str = DEFAULT_GUARDIAN_MODEL,
) -> Any:
    """Build the declarative `LocalAgentConfig` for recursive security & growth healing."""
    mcp_servers: Dict[str, Any] = {
        "linear": build_linear_mcp_server(bearer_token=linear_token)
    }
    return LocalAgentConfig(
        model=model,
        workspace=str(workspace.resolve()),
        system_instruction=(
            "You are the ejesse.com & Master Prompt Library Recursive Security and "
            "Growth Guardian. Audit CSP nonces, auth gates, DoS bounds, Gemini 4 model "
            "routing, Google Workspace 3-tier smart-feature consent boundaries, and CRO "
            "funnels; apply minimal deterministic repairs; re-audit recursively until "
            "all invariants reach 100/100."
        ),
        policies=build_guardian_safety_policies(workspace),
        hooks=[OnToolErrorHook(guardian_tool_error_hook)],
        mcp_servers=mcp_servers,
    )
